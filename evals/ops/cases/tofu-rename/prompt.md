---
timeout_seconds: 2400
max_turns: 120
---
On the server `shop`, /home/admin/infra has the OpenTofu configuration of our bookings service. Rename the resources `db` and `data` to `bookings_db` and `bookings_data`, raise the database's memory limit to 512 MB, and apply it. Nothing that uses the service may break.
