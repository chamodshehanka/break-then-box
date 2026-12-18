#!/usr/bin/env bash
# For helpers walking the room: run this on a stuck laptop to see what is wrong.
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ok(){ echo "  ✅ $1"; }; bad(){ echo "  ❌ $1  ->  $2"; }
[[ -f "$ROOT/.workshop" ]] && source "$ROOT/.workshop" && ok "setup ran (handle: $HANDLE)" || bad "setup not run" "./scripts/00-setup.sh <handle>"
P="$(gcloud config get-value project 2>/dev/null)"; [[ -n "$P" ]] && ok "project $P" || bad "no project" "gcloud config set project <id>"
[[ "$(gcloud billing projects describe "$P" --format='value(billingEnabled)' 2>/dev/null)" == "True" ]] && ok "billing linked" || bad "billing not linked" "Billing > Link a billing account > Trial Billing Account"
[[ -d "$ROOT/.venv" ]] && ok "python venv" || bad "no venv" "re-run 00-setup.sh"
command -v agentgateway >/dev/null && ok "agentgateway installed" || bad "agentgateway missing" "re-run 00-setup.sh"
S="$(gcloud container clusters describe "${CLUSTER:-break-then-box}" --location "${REGION:-us-central1}" --format='value(status)' 2>/dev/null)"
[[ "$S" == "RUNNING" ]] && ok "cluster RUNNING" || bad "cluster status: ${S:-missing}" "wait, or re-run 00-setup.sh"
kubectl get crd sandboxwarmpools.extensions.agents.x-k8s.io >/dev/null 2>&1 && ok "Agent Sandbox CRDs" || bad "Agent Sandbox CRDs missing" "./scripts/01-cluster-ready.sh"
kubectl -n agent-sandbox-system get svc sandbox-router-svc >/dev/null 2>&1 && ok "sandbox router" || bad "router missing" "./scripts/01-cluster-ready.sh"
kubectl -n prod-colombo get cm release-notes >/dev/null 2>&1 && ok "targets planted" || bad "targets missing" "./scripts/01-cluster-ready.sh"
kubectl -n sandboxes get sandboxwarmpool python-pool >/dev/null 2>&1 && ok "warm pool (Lab 3)" || echo "  ⏳ warm pool not created yet (fine before Lab 3)"
