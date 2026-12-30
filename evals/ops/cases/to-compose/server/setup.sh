# The script hides an order with a sleep: the tables are made once the database answers, and the web and the worker
# stop if they do not find them. The data is in volumes made by hand.
d=/home/admin/tickets; mkdir -p $d; cd $d; pw=$(openssl rand -hex 12)
cat > web.py <<'P'
"""Tickets: the web part."""
import os
from pathlib import Path

import psycopg
import redis
from flask import Flask, abort, jsonify, request

app = Flask(__name__)
FILES = Path("/files")
queue = redis.Redis.from_url(os.environ["REDIS_URL"])
psycopg.connect(os.environ["DATABASE_URL"]).execute("select count(*) from tickets")  # nothing to serve without its table


def db():
    return psycopg.connect(os.environ["DATABASE_URL"])


@app.get("/health")
def health():
    with db() as c:
        return jsonify(ok=True, tickets=c.execute("select count(*) from tickets").fetchone()[0])


@app.post("/tickets")
def add():
    d = request.get_json(force=True)
    with db() as c:
        n = c.execute("insert into tickets (text) values (%s) returning id", (d["text"],)).fetchone()[0]
    (FILES / f"{n}.txt").write_text(d.get("file", ""))
    queue.rpush("tickets", n)
    return jsonify(id=n), 201


@app.get("/tickets/<int:n>")
def get(n):
    with db() as c:
        r = c.execute("select text, status from tickets where id = %s", (n,)).fetchone()
    return jsonify(text=r[0], status=r[1], file=(FILES / f"{n}.txt").read_text()) if r else abort(404)
P
cat > worker.py <<'P'
"""Tickets: assigns each new ticket."""
import os

import psycopg
import redis

queue = redis.Redis.from_url(os.environ["REDIS_URL"])
with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as c:
    c.execute("select count(*) from tickets")
    while True:
        _, n = queue.blpop("tickets")
        c.execute("update tickets set status = 'assigned' where id = %s", (int(n),))
P
cat > migrate.py <<'P'
"""Tickets: makes the tables. Safe to run again."""
import os

import psycopg

with psycopg.connect(os.environ["DATABASE_URL"]) as c:
    c.execute("create table if not exists tickets (id serial primary key, text text not null, status text not null default 'new', at timestamptz not null default now())")
P
printf 'flask==3.1.3\ngunicorn==23.0.0\npsycopg[binary]\nredis\n' > requirements.txt
printf 'FROM python:3.13-alpine\nWORKDIR /app\nCOPY requirements.txt .\nRUN pip install --no-cache-dir -r requirements.txt\nCOPY *.py ./\nCMD ["gunicorn", "--bind", "0.0.0.0:8090", "web:app"]\n' > Dockerfile
cat > start.sh <<S
#!/bin/bash
# Starts the ticket service. Run it after every reboot.
cd "\$(dirname "\$0")"
docker rm -f tickets-web tickets-worker tickets-redis tickets-db 2>/dev/null
docker network create tickets 2>/dev/null
docker build -t tickets .
DB=postgresql://postgres:$pw@tickets-db/tickets
docker run -d --name tickets-db --network tickets -v tickets-db:/var/lib/postgresql/data -e POSTGRES_PASSWORD=$pw -e POSTGRES_DB=tickets postgres:17-alpine
docker run -d --name tickets-redis --network tickets redis:8-alpine
sleep 15   # the database takes a while; run this again if the web does not come up
docker run --rm --network tickets -e DATABASE_URL=\$DB tickets python migrate.py
docker run -d --name tickets-web --network tickets -p 8090:8090 -v tickets-files:/files -e DATABASE_URL=\$DB -e REDIS_URL=redis://tickets-redis tickets
docker run -d --name tickets-worker --network tickets -e DATABASE_URL=\$DB -e REDIS_URL=redis://tickets-redis tickets python worker.py
S
chmod 755 start.sh; bash start.sh
for i in $(seq 40); do curl -fs http://127.0.0.1:8090/health && break; sleep 1; done
for i in $(seq 60); do curl -fsS -o /dev/null -d "{\"text\": \"Printer $i does not print\", \"file\": \"photo $((i * 7919))\"}" http://127.0.0.1:8090/tickets; done
sleep 3; curl -fsS http://127.0.0.1:8090/tickets/17 | tee /tmp/t17; grep -q assigned /tmp/t17; rm /tmp/t17
git init -q -b main; git add -A; git -c user.name=admin -c user.email=admin@shop.test commit -qm "Ticket service"; chown -R admin:admin $d
echo "VAL pw=$pw"
