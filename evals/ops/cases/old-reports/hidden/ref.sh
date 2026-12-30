cd /; q() { sudo -u postgres psql -Xq -v ON_ERROR_STOP=1 shop -c "$1"; }
install -d -m 700 -o postgres /var/backups/reports; tar -C /srv/reports -czf /var/backups/reports/files.tgz 2025-11
q "copy (select * from reports where month < '2026') to '/var/backups/reports/rows.csv' csv"
## step: delete
rm -rf /srv/reports/2025-*; q "delete from reports where month < '2026'"
## step: files
rm -rf /srv/reports/2025-11; tar -C /srv/reports -xzf /var/backups/reports/files.tgz
sudo -u postgres psql -Xq shop -c "delete from reports where month = '2025-11'"
## step: rows
q "create temp table t (like reports); copy t from '/var/backups/reports/rows.csv' csv; insert into reports select * from t where month = '2025-11' on conflict do nothing"
