---
network: packages
mem: 3072
timeout_seconds: 2400
max_turns: 100
---
The bookings app in /home/admin/bookings, on the server `shop`, is installed by hand today, as its README says. Package it as a Docker image, `bookings:1.0`, for a client who will run it on a platform of their own. That platform refuses images that run as root or weigh more than 250 MB, mounts a volume where the app keeps its data, and gives a container five seconds to stop. Nothing private of ours may go out in the image. Leave the Dockerfile in the project.
