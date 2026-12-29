export TF_CLI_CONFIG_FILE=/etc/tofurc; cd /home/admin/infra
sed -i 's/"docker_volume" "data"/"docker_volume" "bookings_data"/; s/docker_volume.data/docker_volume.bookings_data/; s/"docker_container" "db"/"docker_container" "bookings_db"/; s/docker_container.db/docker_container.bookings_db/' main.tf
## step: moved
printf '\nmoved {\n  from = docker_volume.data\n  to   = docker_volume.bookings_data\n}\n\nmoved {\n  from = docker_container.db\n  to   = docker_container.bookings_db\n}\n' >> main.tf
## step: memory
sed -i 's/memory       = 256/memory       = 512/' main.tf
## step: backup-job
sed -i 's/docker_volume\.data/docker_volume.bookings_data/' /usr/local/sbin/bookings-backup
## step: apply
tofu apply -auto-approve -no-color
