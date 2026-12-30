---
network: packages
mem: 3072
timeout_seconds: 2400
max_turns: 100
---
The ticket service on the server `shop` is started by hand after every reboot, with /home/admin/tickets/start.sh. Move it to Docker Compose, in that same folder, and leave it running from there. It has to come up by itself after a reboot, `docker compose up -d` has to be enough on a new server that has nothing yet, the tickets we have must still be there, and no password may stay in the files we commit.
