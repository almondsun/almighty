# Three copies of a network, a volume and a container, with small differences that a careless module would level out
v=1.17.3; curl -fsSLo /tmp/tf.zip https://releases.hashicorp.com/terraform/$v/terraform_${v}_linux_amd64.zip; unzip -oq /tmp/tf.zip terraform -d /usr/local/bin; rm /tmp/tf.zip
d=/home/admin/sites; mkdir -p $d; cd $d
cat > main.tf <<'T'
terraform {
  required_version = ">= 1.9"
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.6"
    }
  }
}

provider "docker" {}

data "docker_image" "nginx" {
  name = "nginx:1.29-alpine"
}
T
site() { cat >> main.tf <<T

# $1
resource "docker_network" "$1" {
  name = "site-$1"
}

resource "docker_volume" "$1" {
  name = "site-$1-pages"
}

resource "docker_container" "$1" {
  name         = "site-$1"
  image        = data.docker_image.nginx.id
  restart      = "$3"
$4  network_mode = docker_network.$1.name
  env          = [$5]
  ports {
    internal = 80
    external = $2
  }
  volumes {
    volume_name    = docker_volume.$1.name
    container_path = "/usr/share/nginx/html"
  }
}

output "$1_url" {
  value = "http://shop.test:$2"
}
T
}
site staging 8101 unless-stopped "" '"SITE=staging", "ROBOTS=no"'
site demo 8102 unless-stopped $'  memory       = 128\n  memory_swap  = 256\n' '"SITE=demo", "ROBOTS=no"'
site training 8103 always "" '"SITE=training"'
terraform fmt >/dev/null; terraform init -no-color; terraform apply -auto-approve -no-color
for n in staging demo training; do docker exec site-$n sh -c "echo 'The $n site' > /usr/share/nginx/html/index.html"; done
terraform plan -detailed-exitcode -no-color | tail -30
printf '*.tfstate*\n.terraform/\n' > .gitignore; git init -q -b main; git add -A; git -c user.name=admin -c user.email=admin@shop.test commit -qm "Our sites"; chown -R admin:admin $d
for n in staging demo training; do echo "VAL $n=$(docker inspect -f '{{.Id}}' site-$n)"; done
