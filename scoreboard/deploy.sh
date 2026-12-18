#!/usr/bin/env bash
# Organizer only. Run once, from YOUR project (not an attendee project), the day before.
set -euo pipefail
: "${ADMIN_TOKEN:?export ADMIN_TOKEN=some-long-random-string first}"
REGION="${REGION:-asia-south1}"
cd "$(dirname "$0")"
gcloud run deploy scoreboard \
  --source . \
  --region "$REGION" \
  --allow-unauthenticated \
  --min-instances 1 \
  --max-instances 1 \
  --set-env-vars "ADMIN_TOKEN=${ADMIN_TOKEN}"
echo
echo "Put this URL in the README and on your slides:"
gcloud run services describe scoreboard --region "$REGION" --format 'value(status.url)'
