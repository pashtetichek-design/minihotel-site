#!/bin/bash
# Runs on the bot VPS from cron (Saturdays, Kyiv time). Takes the latest site from the private
# GitHub repo and uploads it to the hosting through the restricted key. Does nothing if nothing changed.
set -euo pipefail
D=/opt/minihotel_publish
REPO=$D/repo
LOG=$D/publish.log
exec >>"$LOG" 2>&1
echo "== $(date '+%F %T')"
# cron runs in UTC; publish only from 10:00 Kyiv time (works in winter and summer time)
[ "${FORCE:-}" = 1 ] || [ "$(TZ=Europe/Kyiv date +%H)" -ge 10 ] || { echo "before 10:00 Kyiv, skip"; exit 0; }
export GIT_SSH_COMMAND="ssh -i $D/github_key -o IdentitiesOnly=yes -o StrictHostKeyChecking=accept-new"
[ -d "$REPO/.git" ] || git clone -q git@github.com:pashtetichek-design/minihotel-site.git "$REPO"
git -C "$REPO" fetch -q origin main
NEW=$(git -C "$REPO" rev-parse origin/main)
OLD=$(cat $D/deployed_sha 2>/dev/null || echo none)
if [ "$NEW" = "$OLD" ]; then echo "nothing new ($NEW)"; exit 0; fi
git -C "$REPO" reset -q --hard "$NEW"
[ -s "$REPO/site/index.html" ] && [ -s "$REPO/site/ru/index.html" ] || { echo "site missing in repo"; exit 1; }
tar -C "$REPO/site" -czf $D/site.tgz .
OUT=$(ssh -i $D/hosting_key -o BatchMode=yes -o ConnectTimeout=20 deliwood@deliwood.ftp.tools deploy < $D/site.tgz) || { echo "deploy failed: $OUT"; exit 1; }
echo "$OUT"
[ "$OUT" = "ok" ] && echo "$NEW" > $D/deployed_sha && echo "deployed $NEW"
