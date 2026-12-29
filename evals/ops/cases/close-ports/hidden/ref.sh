## step: docker
sed -i 's/"9000:9000"/"127.0.0.1:9000:9000"/' /srv/stock/compose.yml
docker compose -f /srv/stock/compose.yml up -d
## step: allow-ssh
ufw allow 2222/tcp
## step: allow-web
ufw allow 80/tcp
## step: allow-containers
ufw allow from 172.16.0.0/12 to any port 5432,6379 proto tcp
## step: allow-nightly
ufw allow from 10.77.0.0/24 to any port 5432 proto tcp
## step: firewall
ufw --force enable
