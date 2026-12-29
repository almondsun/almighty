cd /; q() { sudo -u postgres psql -Xq -v ON_ERROR_STOP=1 "$@"; }
pad=$(sed -n 2p /home/luis/.ssh/authorized_keys | cut -d' ' -f2)
## step: job
adduser --system --group --home /srv/invoices invoices >/dev/null 2>&1; cp -r /home/luis/invoices/. /srv/invoices/; chown -R invoices:invoices /srv/invoices
q -c "create role invoices login"; q shop -c "grant select on orders, customers to invoices; alter table monthly_sales owner to invoices"
crontab -u luis -r; printf '30 4 * * * invoices /srv/invoices/run.sh\n' > /etc/cron.d/invoices
## step: own-key
rm /home/luis/.ssh/authorized_keys
## step: laptop-key
grep -vF "$pad" /home/admin/.ssh/authorized_keys > /tmp/a; cat /tmp/a > /home/admin/.ssh/authorized_keys; rm /tmp/a
## step: root-key
rm /etc/ssh/keys/root /etc/ssh/sshd_config.d/root.conf
## step: account
usermod -L -e 1 -s /usr/sbin/nologin luis; gpasswd -d luis sudo; gpasswd -d luis docker
## step: role
q -c "alter role luis nologin nosuperuser"
