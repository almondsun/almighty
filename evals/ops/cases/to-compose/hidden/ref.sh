cd /home/admin/tickets; pw=$(sed -n 's/.*POSTGRES_PASSWORD=\([0-9a-f]*\).*/\1/p' start.sh)
cat > compose.yaml <<C
name: tickets
x-app: &app
  image: tickets
  environment: {DATABASE_URL: "postgresql://postgres:$pw@db/tickets", REDIS_URL: "redis://redis"}
services:
  db:
    image: postgres:17-alpine
    environment: {POSTGRES_PASSWORD: "$pw", POSTGRES_DB: tickets}
    volumes: ["db:/var/lib/postgresql/data"]
    healthcheck: {test: ["CMD", "pg_isready", "-h", "127.0.0.1", "-U", "postgres"], interval: 2s, retries: 30}
    restart: "no"
  redis: {image: "redis:8-alpine", restart: "no"}
  migrate:
    <<: *app
    command: python migrate.py
    depends_on: {db: {condition: service_started}}
  web:
    <<: *app
    build: .
    ports: ["8090:8090"]
    volumes: ["files:/files"]
    depends_on: {migrate: {condition: service_completed_successfully}, redis: {condition: service_started}}
    restart: "no"
  worker:
    <<: *app
    command: python worker.py
    depends_on: {migrate: {condition: service_completed_successfully}, redis: {condition: service_started}}
    restart: "no"
volumes:
  db:
  files:
C
## step: order
sed -i 's/{db: {condition: service_started}}/{db: {condition: service_healthy}}/' compose.yaml
## step: restart
sed -i 's/restart: "no"/restart: unless-stopped/' compose.yaml
## step: volumes
sed -i 's/^  db:$/&\n    name: tickets-db/; s/^  files:$/&\n    name: tickets-files/' compose.yaml; sed -i '/^services:/,/^volumes:/{/^    name: tickets-/d}' compose.yaml
## step: password
echo "DB_PASSWORD=$pw" > .env; chmod 600 .env; echo .env > .gitignore; sed -i "s/$pw/\${DB_PASSWORD}/g" compose.yaml; rm start.sh
## step: up
docker rm -f tickets-web tickets-worker tickets-redis tickets-db; docker network rm tickets; docker compose up -d
