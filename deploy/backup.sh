#!/usr/bin/env bash
set -euo pipefail
umask 077

backup_dir=/opt/videobes/backups/editx
install -d -m 700 "$backup_dir"
exec 9>"$backup_dir/.lock"
flock -n 9
stage="$(mktemp -d "$backup_dir/.stage.XXXXXXXX")"
trap 'find "$stage" -depth -delete' EXIT

cd /opt/videobes/editx
docker compose exec -T api python - <<'PY' > "$stage/database.db"
import os
import sqlite3
import sys
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as directory:
    target = Path(directory) / 'snapshot.sqlite'
    with sqlite3.connect(os.environ['EDITX_DATABASE']) as live, sqlite3.connect(target) as snapshot:
        live.backup(snapshot)
        if snapshot.execute('PRAGMA integrity_check').fetchall() != [('ok',)]:
            raise RuntimeError('SQLite snapshot failed integrity check')
    sys.stdout.buffer.write(target.read_bytes())
PY

docker compose exec -T api tar -C /data --exclude='./social_media.db' --exclude='./social_media.db-*' -cf - . > "$stage/data.tar"
git rev-parse HEAD > "$stage/revision"
config=(/opt/videobes/config/editx.env /opt/videobes/editx/compose.yaml /etc/apache2/sites-available/editx-preview.conf)
optional=(
    /opt/videobes/editx/.env
    /opt/videobes/config/sympla-monitor.json
    /opt/videobes/config/editx-backup.env
    /etc/apache2/conf-available/videobes-servername.conf
    /etc/apache2/sites-available/000-videobes-default.conf
    /etc/apache2/sites-available/editx.conf
    /etc/apache2/sites-available/editx-le-ssl.conf
    /etc/letsencrypt/renewal-hooks/deploy/editx-apache
    /etc/letsencrypt/live/editx.videobes.com
    /etc/letsencrypt/archive/editx.videobes.com
    /etc/letsencrypt/renewal/editx.videobes.com.conf
)
for path in "${optional[@]}"; do
    if [[ -e "$path" ]]; then
        config+=("$path")
    fi
done
tar -czf "$stage/config.tar.gz" -C / "${config[@]#/}"
(
    cd "$stage"
    sha256sum database.db data.tar revision config.tar.gz > SHA256SUMS
    sha256sum -c SHA256SUMS
    tar -czf archive.tar.gz database.db data.tar revision config.tar.gz SHA256SUMS
    tar -tzf archive.tar.gz >/dev/null
)
stamp="$(date -u +%Y%m%dT%H%M%S%NZ)"
archive="editx-$stamp.tar.gz"
mv -- "$stage/archive.tar.gz" "$backup_dir/$archive"
if [[ -n "${EDITX_OFFSITE_MOUNT:-}" ]]; then
    mountpoint -q -- "$EDITX_OFFSITE_MOUNT"
    external_dir="$EDITX_OFFSITE_MOUNT/editx"
    install -d -m 700 -- "$external_dir"
    install -m 600 -- "$backup_dir/$archive" "$external_dir/.$archive"
    cmp -- "$backup_dir/$archive" "$external_dir/.$archive"
    mv -- "$external_dir/.$archive" "$external_dir/$archive"
fi
find "$backup_dir" -maxdepth 1 -type f -name 'editx-*.tar.gz' -mtime +29 -delete
