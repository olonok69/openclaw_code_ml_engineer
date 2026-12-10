#!/usr/bin/env bash
# Create the methodology's day-start / day-end automations. Needs a running Gateway.
# Usage: REPO=/absolute/path/to/repo TZ_NAME=Europe/Madrid bash automations.sh
set -euo pipefail
REPO="${REPO:?set REPO to the absolute repo path}"
TZ_NAME="${TZ_NAME:-Europe/Madrid}"

openclaw automations create --name day-start --cron "30 8 * * 1-5" --tz "$TZ_NAME" \
  --session isolated --announce --disabled \
  --message "Run \$day start in $REPO and brief me. Stop and ask on unpublished work or any pull error."

openclaw automations create --name day-end --cron "0 18 * * 1-5" --tz "$TZ_NAME" \
  --session isolated --announce --disabled \
  --message "Run \$day end in $REPO up to the push preview. Read me the file list and wait for my OK."

openclaw automations list
echo "Both jobs are created disabled. Enable them after one supervised run."
