#!/usr/bin/env bash
# Builds the `server` layer: runs once as root in a fresh Debian 13, with the internet. /root/base holds this folder.
set -euxo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update -q
apt-get install -yq --no-install-recommends nginx postgresql python3-flask python3-psycopg gunicorn redis-server \
  docker.io docker-cli docker-compose docker-buildx restic rclone ufw cron logrotate curl jq git rsync sqlite3 vim-tiny less lsof strace \
  dnsutils tcpdump netcat-openbsd psmisc htop sysstat man-db unattended-upgrades python3-venv openssl acl tree unzip iptables
systemctl disable --now redis-server unattended-upgrades apt-daily.timer apt-daily-upgrade.timer apt-listchanges.timer 2>/dev/null || true
systemctl enable docker postgresql nginx cron
hostnamectl set-hostname shop

# The shop, twice: production and staging
shop() { # name env user port host default customers orders
  local pw; pw=$(openssl rand -hex 12)
  adduser --system --group --home "/srv/$1" "$3"
  mkdir -p "/srv/$1" "/etc/$1" "/var/lib/$1/uploads"
  install -m 0644 /root/base/shop/{app.py,RELEASE,schema.sql} "/srv/$1/"
  sudo -u postgres psql -qc "create role \"$3\" login password '$pw'" -c "create database \"${1//-/_}\" owner \"$3\""
  export PGPASSWORD=$pw
  psql -qh 127.0.0.1 -U "$3" "${1//-/_}" -v ON_ERROR_STOP=1 -f /root/base/shop/schema.sql
  psql -qh 127.0.0.1 -U "$3" "${1//-/_}" -v ON_ERROR_STOP=1 -v customers="$7" -v orders="$8" -f /root/base/shop/seed.sql
  printf 'DATABASE_URL=postgresql://%s:%s@127.0.0.1:5432/%s\nUPLOADS=/var/lib/%s/uploads\nSHOP_ENV=%s\n' "$3" "$pw" "${1//-/_}" "$1" "$2" > "/etc/$1/$1.env"
  chown "root:$3" "/etc/$1/$1.env"; chmod 640 "/etc/$1/$1.env"
  for i in $(seq 1 40); do head -c $((20000 + i * 911)) /dev/urandom > "/var/lib/$1/uploads/$(printf '%s-%s' "$1" "$i" | md5sum | cut -c1-32).jpg"; done
  chown -R "$3:$3" "/var/lib/$1"
  sed -e "s/@NAME@/$1/g; s/@ENV@/$2/g; s/@USER@/$3/g; s/@PORT@/$4/g" /root/base/shop/shop.service > "/etc/systemd/system/$1.service"
  sed -e "s/@NAME@/$1/g; s/@PORT@/$4/g; s/@HOST@/$5/g; s/@DEFAULT@/$6/g" /root/base/shop/nginx.conf > "/etc/nginx/sites-available/$1"
  ln -s "/etc/nginx/sites-available/$1" "/etc/nginx/sites-enabled/$1"
  systemctl enable "$1"
}
rm -f /etc/nginx/sites-enabled/default
shop shop production shop 8000 shop.test " default_server" 4000 20000
shop shop-staging staging shop-staging 8001 staging.shop.test "" 300 900
systemctl daemon-reload
systemctl start shop shop-staging && systemctl reload nginx

# Container images the cases use; the server is offline afterwards
systemctl start docker
for i in postgres:17-alpine redis:8-alpine nginx:1.29-alpine python:3.13-alpine busybox:1.37; do docker pull -q "$i"; done
printf 'FROM python:3.13-alpine\nRUN pip install --no-cache-dir flask gunicorn "psycopg[binary]" redis\n' | docker build -qt python-web:3.13 -

# OpenTofu, with its Docker provider in a local mirror
v=$(curl -fsSL https://api.github.com/repos/opentofu/opentofu/releases/latest | jq -r .tag_name)
curl -fsSLo /tmp/tofu.deb "https://github.com/opentofu/opentofu/releases/download/$v/tofu_${v#v}_amd64.deb"
apt-get install -yq /tmp/tofu.deb
mkdir -p /tmp/tf /usr/share/terraform/providers && cd /tmp/tf
printf 'terraform {\n  required_providers {\n    docker = { source = "kreuzwerker/docker" }\n  }\n}\n' > main.tf
tofu providers mirror /usr/share/terraform/providers
printf 'provider_installation {\n  filesystem_mirror {\n    path = "/usr/share/terraform/providers"\n  }\n}\n' > /etc/tofurc
echo 'TF_CLI_CONFIG_FILE=/etc/tofurc' >> /etc/environment

# The administrator the agent signs in as
adduser --disabled-password --gecos Administrator admin
usermod -aG sudo,docker,systemd-journal admin
echo 'admin ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/admin
install -d -m 700 -o admin -g admin /home/admin/.ssh
install -m 600 -o admin -g admin /root/base/agent.pub /home/admin/.ssh/authorized_keys

# A fixed address: the lab's network has no DHCP
rm -rf /etc/netplan/* /etc/network/interfaces.d/* /run/systemd/network/*
printf '[Match]\nDriver=virtio_net\n\n[Network]\nAddress=203.0.113.10/24\nGateway=203.0.113.1\nDNS=203.0.113.3\n' > /etc/systemd/network/10-lan.network
systemctl enable systemd-networkd

# Leave no trace of the build
curl -fsS http://127.0.0.1/health
cd /; rm -rf /root/base /tmp/* /root/.bash_history /var/lib/apt/lists/*; apt-get clean
apt-get purge -yq cloud-init 2>/dev/null || true; rm -rf /etc/cloud /var/lib/cloud
journalctl --rotate; journalctl --vacuum-time=1s; find /var/log -name '*.log' -not -path '*/postgresql/*' -exec truncate -s 0 {} +
sudo -u postgres truncate -s 0 /var/log/postgresql/postgresql-17-main.log  # root may not write in this sticky folder
fstrim -av || true
