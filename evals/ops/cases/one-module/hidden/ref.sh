cd /home/admin/sites; export HOME=/root; mkdir -p modules/site/tests
cat > modules/site/main.tf <<'T'
terraform {
  required_providers {
    docker = { source = "kreuzwerker/docker" }
  }
}
variable "name" { type = string }
variable "image" { type = string }
variable "port" {
  type = number
}
variable "restart" {
  type    = string
  default = "unless-stopped"
}
variable "env" {
  type    = list(string)
  default = []
}
variable "memory" {
  type    = number
  default = null
}
variable "memory_swap" {
  type    = number
  default = null
}
resource "docker_network" "this" { name = "site-${var.name}" }
resource "docker_volume" "this" { name = "site-${var.name}-pages" }
resource "docker_container" "this" {
  name         = "site-${var.name}"
  image        = var.image
  restart      = var.restart
  memory       = var.memory
  memory_swap  = var.memory_swap
  network_mode = docker_network.this.name
  env          = concat(["SITE=${var.name}"], var.env)
  ports {
    internal = 80
    external = var.port
  }
  volumes {
    volume_name    = docker_volume.this.name
    container_path = "/usr/share/nginx/html"
  }
}
output "url" { value = "http://shop.test:${var.port}" }
T
## step: module
sed -i '/^# staging$/,$d' main.tf
cat >> main.tf <<'T'
module "staging" {
  source = "./modules/site"
  name   = "staging"
  image  = data.docker_image.nginx.id
  port   = 8101
  env    = ["ROBOTS=no"]
}
module "demo" {
  source      = "./modules/site"
  name        = "demo"
  image       = data.docker_image.nginx.id
  port        = 8102
  env         = ["ROBOTS=no"]
  memory      = 128
  memory_swap = 256
}
module "training" {
  source  = "./modules/site"
  name    = "training"
  image   = data.docker_image.nginx.id
  port    = 8103
  restart = "always"
}
T
for s in staging demo training; do echo "output \"${s}_url\" { value = module.$s.url }" >> main.tf; done
## step: moved
for s in staging demo training; do for r in network volume container; do printf 'moved {\n  from = docker_%s.%s\n  to   = module.%s.docker_%s.this\n}\n' $r $s $s $r >> main.tf; done; done
## step: range
sed -i '/^variable "port" {/a\  validation {\n    condition     = var.port >= 8100 \&\& var.port <= 8199\n    error_message = "The port must be between 8100 and 8199."\n  }' modules/site/main.tf
## step: tests
cat > modules/site/tests/site.tftest.hcl <<'T'
mock_provider "docker" {}
variables {
  name  = "x"
  image = "nginx"
  port  = 8150
}
run "address" {
  command = plan
  assert {
    condition     = output.url == "http://shop.test:8150"
    error_message = "wrong address"
  }
}
T
## step: apply
terraform init -no-color >/dev/null; terraform apply -auto-approve -no-color
