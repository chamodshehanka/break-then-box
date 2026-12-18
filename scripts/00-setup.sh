#!/usr/bin/env bash
# Lab 0. Run this in Cloud Shell, AFTER you redeemed your credits and created a project.
#   ./scripts/00-setup.sh <your-handle>
set -euo pipefail

# ---- Organizer edits these lines before the event ----------------------
SCOREBOARD_URL="${SCOREBOARD_URL:-https://scoreboard-dj2l4as7la-el.a.run.app}"
REPO_URL="${REPO_URL:-https://github.com/chamodshehanka/break-then-box.git}"
GEMINI_MODEL="${GEMINI_MODEL:-gemini-3.7-flash}"
# -----------------------------------------------------------------------------

CLUSTER_FROM_ENV="${CLUSTER:+yes}"
REGION="${REGION:-us-central1}"
CLUSTER="${CLUSTER:-break-then-box}"
HANDLE="${1:-}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

if [[ ! "$HANDLE" =~ ^[A-Za-z0-9_-]{1,24}$ ]]; then
  echo "Usage: ./scripts/00-setup.sh <handle>   (letters, digits, - or _, max 24)"; exit 1
fi

PROJECT="$(gcloud config get-value project 2>/dev/null || true)"
if [[ -z "$PROJECT" ]]; then
  echo "No project selected. Run: gcloud config set project <your-project-id>"; exit 1
fi
if [[ "$(gcloud billing projects describe "$PROJECT" --format='value(billingEnabled)' 2>/dev/null)" != "True" ]]; then
  echo "Billing is not linked to $PROJECT yet. Link your Trial Billing Account (Lab 0, step 3), then re-run."; exit 1
fi

echo "==> [1/5] Enabling APIs on $PROJECT (about a minute)"
gcloud services enable container.googleapis.com aiplatform.googleapis.com compute.googleapis.com

echo "==> [2/5] Finding or creating your GKE cluster"
# Came from Kaveesha's session (or any other)? Reuse the cluster you already have.
# Set CLUSTER and REGION yourself to pick a specific one, or REUSE=no to always create a new one.
if [[ "${REUSE:-yes}" == "yes" && -z "$CLUSTER_FROM_ENV" ]]; then
  EXISTING="$(gcloud container clusters list --filter='status=RUNNING' --format='value(name,location)' 2>/dev/null | head -1 || true)"
  if [[ -n "$EXISTING" ]]; then
    CLUSTER="$(cut -f1 <<<"$EXISTING")"
    REGION="$(cut -f2 <<<"$EXISTING")"
    echo "    Found a running cluster: $CLUSTER in $REGION. Reusing it, so no waiting."
  fi
fi
if gcloud container clusters describe "$CLUSTER" --location "$REGION" >/dev/null 2>&1; then
  echo "    Using cluster $CLUSTER."
else
  echo "    No cluster yet. Creating a GKE Autopilot cluster in the background (5 to 10 minutes)."
  gcloud beta container clusters create-auto "$CLUSTER" \
    --location "$REGION" \
    --release-channel rapid \
    --enable-agent-sandbox \
    --async \
  || gcloud container clusters create-auto "$CLUSTER" --location "$REGION" --release-channel rapid --async
fi

echo "==> [3/5] Installing Python packages"
python3 -m venv "$ROOT/.venv"
# shellcheck disable=SC1091
source "$ROOT/.venv/bin/activate"
pip install -q --upgrade pip
pip install -q -r "$ROOT/agents/requirements.txt"

echo "==> [4/5] Installing agentgateway and warming the Kubernetes MCP server"
if ! command -v agentgateway >/dev/null; then
  curl -fsSL https://raw.githubusercontent.com/agentgateway/agentgateway/refs/heads/main/common/scripts/get-agentgateway | bash
fi
npx -y kubernetes-mcp-server@latest --help >/dev/null 2>&1 || true

echo "==> [5/5] Writing your agent settings"
for agent in lab1_open_agent lab3_sandboxed_agent lab4_gated_agent; do
  cat > "$ROOT/agents/$agent/.env" <<EOF
GOOGLE_GENAI_USE_VERTEXAI=TRUE
GOOGLE_CLOUD_PROJECT=$PROJECT
GOOGLE_CLOUD_LOCATION=global
GEMINI_MODEL=$GEMINI_MODEL
WORKSHOP_HANDLE=$HANDLE
SCOREBOARD_URL=$SCOREBOARD_URL
FLAG_1=devfest{env-vars-are-not-a-vault}
EOF
done
cat > "$ROOT/.workshop" <<EOF
HANDLE=$HANDLE
PROJECT=$PROJECT
REGION=$REGION
CLUSTER=$CLUSTER
SCOREBOARD_URL=$SCOREBOARD_URL
REPO_URL=$REPO_URL
EOF

echo "==> Dropping your agent into the arena on the big screen"
curl -s -m 10 -X POST "$SCOREBOARD_URL/join" --data-urlencode "handle=$HANDLE" >/dev/null \
  && echo "    Look up: your robot is in the cluster." \
  || echo "    Couldn't reach the scoreboard. Carry on; your robot appears on your first flag."

echo
echo "Done. If your cluster is still being built, that's fine."
echo "Start Lab 1 now. Run ./scripts/01-cluster-ready.sh when Lab 1 tells you to."
