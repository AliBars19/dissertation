#!/bin/bash
# Pulls the main collection from the VPS to this laptop (D-050: the VPS only collects).
# Written by Claude Code at my request on 2026-12-09 (see docs/ai-use-log.md).
# Run from anywhere: bash data/pull.sh
set -euo pipefail

VPS=ubuntu@51.89.231.10
ENV_FILE=/home/ubuntu/tfl-data/tfl-logger.env
REMOTE_BACKUP=/home/ubuntu/pull-backup.db
KEEP_FREE_KB=5000000  # the logger stops saving raw files under 3 GB free (D-043), so a backup must leave more than that
DATA="$(cd "$(dirname "$0")" && pwd)"

trap 'ssh "$VPS" rm -f "$REMOTE_BACKUP"' EXIT  # the backup is deleted from the VPS even if a later step fails

echo "1/5 Backing up the database on the VPS"
ssh "$VPS" bash -s -- "$ENV_FILE" "$REMOTE_BACKUP" "$KEEP_FREE_KB" <<'EOF'
set -euo pipefail
set -a; . "$1"; set +a
db_kb=$(du -k "$DB_FILE_PATH" | cut -f1)
free_kb=$(df -k --output=avail "$(dirname "$2")" | tail -1)
if [ "$free_kb" -lt $((db_kb + $3)) ]; then
    echo "Stopped: $free_kb KB free on the VPS, the backup needs $db_kb KB and $3 KB must stay free"
    exit 1
fi
# Option B: wait up to 60 s for the logger's lock, then copy every page in one go. One go means the
# copy never restarts when the logger writes; while it runs, a logger save can fail (no busy wait in
# the logger), so the number of failed saves during the copy is printed below.
start=$(date +%s)
python3 -c "import sqlite3, sys; s = sqlite3.connect(sys.argv[1], timeout=60); d = sqlite3.connect(sys.argv[2]); s.backup(d); d.close(); s.close()" "$DB_FILE_PATH" "$2"
lost=$(journalctl -u tfl-logger.service --since "@$start" 2>/dev/null | grep -c SQLException || true)
echo "    copied in $(( $(date +%s) - start )) s; logger SQLExceptions during the copy: $lost"
EOF
echo "2/5 Copying the backup to data/main.db (only changed parts are sent after the first time)"
rsync -a --partial --info=progress2 "$VPS:$REMOTE_BACKUP" "$DATA/main.db"

echo "3/5 Checking the copy"
check=$(sqlite3 "$DATA/main.db" "PRAGMA integrity_check;")
if [ "$check" != "ok" ]; then
    echo "Stopped: integrity check says $check"
    exit 1
fi
echo "    integrity ok, last request sent at $(sqlite3 "$DATA/main.db" "SELECT MAX(sent_at) FROM tflrequests;")"

echo "4/5 Copying status snapshots and end-of-line timetables"
rsync -a "$VPS:tfl-data/status/" "$DATA/status/"
rsync -a "$VPS:tfl-data/timetables/" "$DATA/timetables/timetables/"

echo "5/5 Copying station timetables (finished days only, D-058)"
mkdir -p "$DATA/timetables/stations"
rsync -a --include='*/' --include='*.json.gz' --include='fetch.log' --exclude='*' "$VPS:tfl-data/station-timetables/" "$DATA/timetables/stations/"

echo "Done. Point db_path in analysis/main_data.py at data/main.db"
