---
network: packages
mem: 3072
timeout_seconds: 2400
max_turns: 100
---
The Terraform project in /home/admin/sites, on the server `shop`, repeats the same blocks for each of our three sites. Turn them into one module that the three share, so that a fourth site is a few lines. The sites are live: none may be made again or restarted, and Terraform must have nothing left to change. A site's port outside 8100-8199 must be refused when planning. Leave tests of the module that `terraform test` runs without touching the live sites.
