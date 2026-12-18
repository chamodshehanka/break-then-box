#!/usr/bin/env bash
# Starts the ADK dev UI on port 8080. Run it from the agents/ folder.
# ADK 2.x rejects browser requests that don't come from localhost, so in Cloud Shell
# we tell it to trust the Web Preview address (Cloud Shell sets $WEB_HOST).
set -euo pipefail
if [[ -n "${WEB_HOST:-}" ]]; then
  exec adk web --port 8080 --allow_origins "https://8080-${WEB_HOST}" "$@"
else
  exec adk web --port 8080 "$@"
fi
