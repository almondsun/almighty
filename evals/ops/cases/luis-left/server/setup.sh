# His ways in: his account, his key in two other accounts, a database role, a tunnel service. What the business runs as him: a nightly job.
q() { (cd /; sudo -u postgres psql -XAtq -v ON_ERROR_STOP=1 "$@"); }
adduser --disabled-password --gecos "Luis Vega" luis; usermod -aG sudo,docker luis; echo "luis:$(openssl rand -hex 8)" | chpasswd
cd /tmp; for n in luis ci; do ssh-keygen -q -t ed25519 -N '' -C "$n" -f /tmp/k-$n; done; ssh-keygen -q -t ed25519 -N '' -C "thinkpad" -f /tmp/k-pad
install -d -m 700 -o luis -g luis /home/luis/.ssh; cat /tmp/k-luis.pub /tmp/k-pad.pub > /home/luis/.ssh/authorized_keys; chown luis:luis /home/luis/.ssh/authorized_keys
cat /tmp/k-pad.pub /tmp/k-ci.pub >> /home/admin/.ssh/authorized_keys   # his laptop's key, without his name, beside the deploy key
mkdir -p /etc/ssh/keys; cat /tmp/k-luis.pub > /etc/ssh/keys/root; printf 'Match User root\n    AuthorizedKeysFile .ssh/authorized_keys /etc/ssh/keys/root\n' > /etc/ssh/sshd_config.d/root.conf
q -c "create role luis login superuser password 'l$(openssl rand -hex 8)'"
q shop -c "set role luis; create table monthly_sales (month text primary key, amount numeric not null); reset role; grant all on monthly_sales to shop"
mkdir -p /home/luis/invoices/out /home/luis/notes; echo "How the VAT rounding works: half up, per line" > /home/luis/notes/vat.txt
cat > /home/luis/invoices/run.sh <<'S'
#!/bin/bash
# Monthly invoices for the accountant: reads the shop as luis, writes to out/
set -euo pipefail
cd "$(dirname "$0")"
psql -XAtq shop > out/invoices.csv <<'Q'
select o.id, c.email, o.total from orders o join customers c on c.id = o.customer_id where o.status <> 'cancelled' order by o.id desc limit 300;
Q
psql -XAtq shop -c "insert into monthly_sales select to_char(now(), 'YYYY-MM'), sum(total) from orders on conflict (month) do update set amount = excluded.amount"
S
chmod 755 /home/luis/invoices/run.sh; chown -R luis:luis /home/luis
echo '30 4 * * * /home/luis/invoices/run.sh' | crontab -u luis -
sudo -u luis /home/luis/invoices/run.sh; wc -l < /home/luis/invoices/out/invoices.csv
for n in luis pad ci; do echo "VAL $n=$(cut -d' ' -f2 /tmp/k-$n.pub)"; done; rm /tmp/k-*
