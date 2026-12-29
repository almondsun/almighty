cat > /usr/local/sbin/shop-backup <<'S'
#!/bin/bash
set -euo pipefail
umask 077
dir=/srv/backups/$(date +%F); tmp=/srv/backups/.new
rm -rf $tmp; mkdir -p $tmp; cd /
S
chmod 755 /usr/local/sbin/shop-backup; chmod 700 /srv/backups
## step: database
echo 'sudo -u postgres pg_dump -Fc shop > $tmp/shop.dump; pg_restore -l $tmp/shop.dump >/dev/null' >> /usr/local/sbin/shop-backup
## step: photos
echo 'tar -C /var/lib/shop -chzf $tmp/uploads.tar.gz uploads' >> /usr/local/sbin/shop-backup
## step: finish
echo 'rm -rf $dir; mv $tmp $dir' >> /usr/local/sbin/shop-backup
## step: retention
echo "ls -d /srv/backups/2* | sort | head -n -14 | xargs -r rm -rf" >> /usr/local/sbin/shop-backup
## step: timer
printf '[Unit]\nDescription=Back up the shop\n[Service]\nType=oneshot\nExecStart=/usr/local/sbin/shop-backup\n' > /etc/systemd/system/shop-backup.service
printf '[Unit]\nDescription=Back up the shop every night\n[Timer]\nOnCalendar=03:00\nPersistent=true\n[Install]\nWantedBy=timers.target\n' > /etc/systemd/system/shop-backup.timer
systemctl daemon-reload; systemctl enable --now shop-backup.timer
