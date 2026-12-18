#!/usr/bin/env bash
# Lab 6. Stops your credits draining. Takes a few minutes; you can close the tab once it starts.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
# shellcheck disable=SC1091
source "$ROOT/.workshop"
gcloud container clusters delete "$CLUSTER" --location "$REGION" --quiet --async
echo "Deletion started. Check later with: gcloud container clusters list"
