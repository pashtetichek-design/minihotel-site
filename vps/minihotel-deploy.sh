#!/bin/bash
# Forced command for the news-publishing SSH key of minihotel.com.ua.
# The key can run ONLY this script (see authorized_keys line), and this script
# only ever writes inside SITE_DIR. Other sites on the account are never touched.
#
#   ssh ... status            -> prints the date of the last backup and the news count
#   ssh ... deploy < site.tgz -> backs up www, replaces site pages from the archive, rolls back on error
#   ssh ... rollback          -> restores the latest backup
set -euo pipefail
umask 022

SITE_DIR="/home/deliwood/minihotel.com.ua/www"
WORK="/home/deliwood/minihotel.com.ua/.publish"        # next to www, not reachable from the web
BACKUPS="$WORK/backups"
KEEP=8                                                  # keep the last 8 weekly backups
PROTECT=("config.php")                                  # never overwritten or deleted

mkdir -p "$BACKUPS"
LOG="$WORK/publish.log"
log() { echo "$(date '+%F %T') $*" | tee -a "$LOG" >&2; }

backup() {
  local f="$BACKUPS/www_$(date +%Y%m%d_%H%M%S).tar.gz"
  tar -C "$SITE_DIR" -czf "$f" .
  ls -1t "$BACKUPS"/www_*.tar.gz | tail -n +$((KEEP + 1)) | xargs -r rm -f
  echo "$f"
}

restore() {
  local f="$1" keep_dir
  keep_dir="$(mktemp -d "$WORK/keep.XXXX")"
  for p in "${PROTECT[@]}"; do [ -e "$SITE_DIR/$p" ] && cp -p "$SITE_DIR/$p" "$keep_dir/"; done
  find "$SITE_DIR" -mindepth 1 -maxdepth 1 -exec rm -rf {} +
  tar -C "$SITE_DIR" -xzf "$f"
  for p in "${PROTECT[@]}"; do [ -e "$keep_dir/$p" ] && cp -p "$keep_dir/$p" "$SITE_DIR/"; done
  rm -rf "$keep_dir"
}

case "${SSH_ORIGINAL_COMMAND:-}" in
  status)
    echo "last backup: $(ls -1t "$BACKUPS"/www_*.tar.gz 2>/dev/null | head -1 || echo none)"
    echo "pages: $(find "$SITE_DIR" -name index.html | wc -l)"
    ;;
  rollback)
    last="$(ls -1t "$BACKUPS"/www_*.tar.gz | head -1)"
    restore "$last"; log "rollback to $last"; echo "restored $last"
    ;;
  deploy)
    stage="$(mktemp -d "$WORK/stage.XXXX")"; trap 'rm -rf "$stage"' EXIT
    head -c 200000000 > "$stage/site.tgz"                      # at most 200 MB from stdin
    # refuse absolute paths, "..", links and device files inside the archive
    if tar -tzvf "$stage/site.tgz" | awk '{print substr($1,1,1)}' | grep -qv '[-d]'; then log "refused: links or special files"; exit 3; fi
    if tar -tzf "$stage/site.tgz" | grep -Eq '(^/|(^|/)\.\.(/|$))'; then log "refused: unsafe paths"; exit 3; fi
    mkdir "$stage/new"; tar -C "$stage/new" -xzf "$stage/site.tgz" --no-same-owner --no-same-permissions
    for p in "${PROTECT[@]}"; do rm -f "$stage/new/$p"; done
    # sanity checks on the new site before it goes live
    [ -s "$stage/new/index.html" ] && [ -s "$stage/new/ru/index.html" ] && [ -s "$stage/new/send.php" ] || { log "refused: site incomplete"; exit 4; }
    if grep -rIlE --include='*.html' 'Хрещатик|Крещатик|streetAddress' "$stage/new" >/dev/null; then log "refused: street address found"; exit 5; fi
    if grep -rhoIE --include='*.html' '\+?38[ (]*0[0-9]{2}[) -]*[0-9]{3}[ -]*[0-9]{2}[ -]*[0-9]{2}' "$stage/new" | tr -cd '0-9\n' | sort -u | grep -v '^380975741760$' | grep -q .; then
      log "refused: unknown phone number"; exit 5; fi
    bk="$(backup)"; log "backup $bk"
    if ! ( cd "$stage/new" && tar -cf - . ) | tar -C "$SITE_DIR" -xf - ; then
      log "copy failed, rolling back"; restore "$bk"; exit 6; fi
    # files are only added or replaced, never deleted, so nothing else in www is lost
    [ -s "$SITE_DIR/index.html" ] || { log "index missing after deploy, rolling back"; restore "$bk"; exit 7; }
    log "deploy ok"; echo "ok"
    ;;
  *)
    echo "allowed commands: status | deploy | rollback" >&2; exit 2 ;;
esac
