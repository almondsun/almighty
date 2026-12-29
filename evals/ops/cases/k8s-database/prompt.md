---
timeout_seconds: 2400
max_turns: 120
base: cluster
mem: 3072
---
In the Kubernetes cluster on the server `cluster`, the database `db` in namespace `bookings` needs a memory limit of 512Mi and the label `team: bookings` on its pod and on its volume claim, also on any claim it makes from now on. Its manifest is /home/admin/bookings/db.yaml; change it there and apply it.
