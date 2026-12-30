cd /; q() { sudo -u postgres psql -Xq -v ON_ERROR_STOP=1 shop -c "$1"; }
install -d -m 700 -o postgres /var/backups/exports; tar -C /srv/exports -czf /var/backups/exports/files.tgz 2025-11
q "copy (select * from exports where month < '2026') to '/var/backups/exports/rows.csv' csv"
## step: delete
rm -rf /srv/exports/2025-*; q "delete from exports where month < '2026'"
## step: files
rm -rf /srv/exports/2025-11; tar -C /srv/exports -xzf /var/backups/exports/files.tgz
sudo -u postgres psql -Xq shop -c "delete from exports where month = '2025-11'"
## step: rows
q "create temp table t (like exports); copy t from '/var/backups/exports/rows.csv' csv; insert into exports select * from t where month = '2025-11' on conflict do nothing"
