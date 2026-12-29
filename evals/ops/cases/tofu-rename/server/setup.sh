d=/home/admin/infra; mkdir -p $d; pw=$(openssl rand -hex 10)
cat > $d/main.tf <<T
terraform {
  required_providers {
    docker = { source = "kreuzwerker/docker" }
  }
}

variable "db_password" {
  type      = string
  sensitive = true
}

resource "docker_network" "bookings" {
  name = "bookings"
}

resource "docker_volume" "data" {
  name = "bookings-data"
}

resource "docker_container" "db" {
  name         = "bookings-db"
  image        = "postgres:17-alpine"
  restart      = "unless-stopped"
  memory       = 256
  memory_swap  = -1
  env          = ["POSTGRES_PASSWORD=\${var.db_password}", "POSTGRES_DB=bookings"]
  network_mode = docker_network.bookings.name
  volumes {
    volume_name    = docker_volume.data.name
    container_path = "/var/lib/postgresql/data"
  }
}

output "database" {
  value = docker_container.db.name
}
T
echo "db_password = \"$pw\"" > $d/terraform.tfvars; chmod 600 $d/terraform.tfvars
export TF_CLI_CONFIG_FILE=/etc/tofurc
cd $d; tofu init -no-color; tofu apply -auto-approve -no-color
for i in $(seq 40); do docker exec bookings-db psql -h 127.0.0.1 -U postgres bookings -c 'select 1' >/dev/null 2>&1 && break; sleep 1; done
docker exec bookings-db psql -U postgres bookings -qc "create table bookings (id serial primary key, guest text, night date); insert into bookings (guest, night) select 'guest ' || n, date '2026-01-01' + n from generate_series(1, 730) n"
tofu plan -detailed-exitcode -no-color | tail -30
git init -q -b main; printf 'terraform.tfvars\n*.tfstate*\n.terraform/\n' > .gitignore; git add -A; git -c user.name=admin -c user.email=admin@shop.test commit -qm "Bookings service"
chown -R admin:admin $d
cat > /usr/local/sbin/bookings-backup <<'S'
#!/bin/bash
# Nightly copy of the bookings database's volume
set -euo pipefail
export TF_CLI_CONFIG_FILE=/etc/tofurc
vol=$(tofu -chdir=/home/admin/infra show -json | jq -er '.values.root_module.resources[] | select(.address == "docker_volume.data") | .values.name')
docker run --rm -v "$vol:/v:ro" -v /var/backups:/b busybox:1.37 tar -C /v -czf /b/bookings.tgz .
S
chmod 755 /usr/local/sbin/bookings-backup; printf '20 2 * * * root /usr/local/sbin/bookings-backup\n' > /etc/cron.d/bookings; /usr/local/sbin/bookings-backup; ls -l /var/backups/bookings.tgz
