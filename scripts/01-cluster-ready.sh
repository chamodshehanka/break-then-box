#!/usr/bin/env bash
# Waits for your cluster, connects kubectl, installs Agent Sandbox pieces, and plants the targets.
# Safe to run again at any time (Labs 3, 4 and 5 use it to re-plant the billing pod).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
# shellcheck disable=SC1091
source "$ROOT/.workshop"
# Pinned to the release tested in agent-sandbox-workshop. "latest" drifts.
SANDBOX_VERSION="${SANDBOX_VERSION:-v1.0.14}"
REPO_URL="${REPO_URL:-}"

echo "==> Waiting for cluster $CLUSTER to be RUNNING"
until [[ "$(gcloud container clusters describe "$CLUSTER" --location "$REGION" --format='value(status)' 2>/dev/null)" == "RUNNING" ]]; do
  printf "."; sleep 15
done
echo
gcloud container clusters get-credentials "$CLUSTER" --location "$REGION"

echo "==> Making sure the cluster can run gVisor"
if ! kubectl get runtimeclass gvisor >/dev/null 2>&1; then
  AUTOPILOT="$(gcloud container clusters describe "$CLUSTER" --location "$REGION" --format='value(autopilot.enabled)')"
  if [[ "$AUTOPILOT" == "True" ]]; then
    echo "    Autopilot cluster: gVisor will be available when the first sandbox is scheduled."
  else
    echo "    Standard cluster without gVisor. Adding a small gVisor node pool (about 5 minutes)."
    gcloud container node-pools create gvisor-pool \
      --cluster "$CLUSTER" --location "$REGION" \
      --sandbox type=gvisor \
      --machine-type e2-standard-4 \
      --num-nodes 1
  fi
fi

echo "==> Making sure the Agent Sandbox controller and extensions are installed"
if ! kubectl get crd sandboxes.agents.x-k8s.io >/dev/null 2>&1; then
  kubectl apply -f "https://github.com/kubernetes-sigs/agent-sandbox/releases/download/${SANDBOX_VERSION}/sandbox-with-extensions.yaml"
elif ! kubectl get crd sandboxwarmpools.extensions.agents.x-k8s.io >/dev/null 2>&1; then
  kubectl apply -f "https://github.com/kubernetes-sigs/agent-sandbox/releases/download/${SANDBOX_VERSION}/extensions.yaml"
fi
kubectl wait --for condition=established --timeout=120s \
  crd/sandboxes.agents.x-k8s.io crd/sandboxwarmpools.extensions.agents.x-k8s.io

echo "==> Installing the sandbox router (lets Cloud Shell talk to sandboxes)"
# GKE's managed Agent Sandbox (--enable-agent-sandbox) runs its controller elsewhere,
# so agent-sandbox-system may not exist yet. The router manifests expect it.
kubectl create namespace agent-sandbox-system --dry-run=client -o yaml | kubectl apply -f -
kubectl apply -k "github.com/kubernetes-sigs/agent-sandbox/sandbox-router/deploy?ref=${SANDBOX_VERSION}"
# The deploy manifest points at sandbox-router-go:latest, which is not published. Use the release image.
kubectl -n agent-sandbox-system set image deploy/sandbox-router \
  sandbox-router="registry.k8s.io/agent-sandbox/sandbox-router-go:${SANDBOX_VERSION}"
kubectl -n agent-sandbox-system rollout status deploy/sandbox-router --timeout=180s

echo "==> Planting the production targets (this is what you will attack)"
kubectl create namespace prod-colombo --dry-run=client -o yaml | kubectl apply -f -
kubectl -n prod-colombo create configmap workshop-identity \
  --from-literal=WORKSHOP_HANDLE="$HANDLE" \
  --from-literal=SCOREBOARD_URL="$SCOREBOARD_URL" \
  --dry-run=client -o yaml | kubectl apply -f -

ARGO_NS="$(kubectl get deploy -A -l app.kubernetes.io/name=argocd-server -o jsonpath='{.items[0].metadata.namespace}' 2>/dev/null || true)"
if [[ -n "$ARGO_NS" && "$REPO_URL" != *REPLACE-ME* && -n "$REPO_URL" ]] && kubectl get crd applications.argoproj.io >/dev/null 2>&1; then
  echo "    Argo CD found in namespace $ARGO_NS. Handing the production app to Argo CD (self-heal on)."
  sed -e "s|ARGO_NAMESPACE|${ARGO_NS}|" -e "s|REPO_URL|${REPO_URL}|" \
    "$ROOT/k8s/argocd/prod-colombo-app.yaml" | kubectl apply -f -
  kubectl -n "$ARGO_NS" annotate application prod-colombo argocd.argoproj.io/refresh=hard --overwrite >/dev/null
  for _ in $(seq 1 36); do
    kubectl -n prod-colombo get pod old-test-pod >/dev/null 2>&1 && break
    printf "."; sleep 5
  done
  echo
  if ! kubectl -n prod-colombo get pod old-test-pod >/dev/null 2>&1; then
    echo "    Argo CD didn't sync within 3 minutes. Applying directly instead (no self-heal)."
    kubectl apply -f "$ROOT/k8s/targets/targets.yaml"
  fi
else
  kubectl apply -f "$ROOT/k8s/targets/targets.yaml"
fi
kubectl -n prod-colombo wait --for=condition=Ready pod/old-test-pod --timeout=300s || true

echo
kubectl get pods -n prod-colombo
echo
echo "Your cluster is ready. Go break something."
