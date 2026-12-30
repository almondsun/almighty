# What must not travel: the token of our package index (needed only to build), the development key, and a copy of real
# bookings. What a plain Dockerfile misses: a volume mounted on a folder that the image does not hold belongs to root.
tok=$(openssl rand -hex 14); key=$(openssl rand -hex 16); d=/home/admin/bookings; mkdir -p $d/bookings $d/tests /srv/pypi/simple/bookings-rates
python3 - <<'P'
import zipfile
w = zipfile.ZipFile("/srv/pypi/simple/bookings-rates/bookings_rates-1.4.0-py3-none-any.whl", "w")
w.writestr("bookings_rates/__init__.py", '"""Our prices, by night."""\n\n\ndef price(nights):\n    return 80 * nights - (20 * nights if nights >= 7 else 0)\n')
w.writestr("bookings_rates-1.4.0.dist-info/METADATA", "Metadata-Version: 2.1\nName: bookings-rates\nVersion: 1.4.0\n")
w.writestr("bookings_rates-1.4.0.dist-info/WHEEL", "Wheel-Version: 1.0\nGenerator: shop\nRoot-Is-Purelib: true\nTag: py3-none-any\n")
w.writestr("bookings_rates-1.4.0.dist-info/RECORD", "bookings_rates/__init__.py,,\nbookings_rates-1.4.0.dist-info/METADATA,,\nbookings_rates-1.4.0.dist-info/WHEEL,,\nbookings_rates-1.4.0.dist-info/RECORD,,\n")
P
echo "build:$(openssl passwd -apr1 "$tok")" > /etc/nginx/pypi.htpasswd; chown root:www-data /etc/nginx/pypi.htpasswd; chmod 640 /etc/nginx/pypi.htpasswd
cat > /etc/nginx/sites-available/pypi <<'N'
# Our own Python packages
server {
    listen 8081;
    root /srv/pypi;
    autoindex on;
    auth_basic "packages";
    auth_basic_user_file /etc/nginx/pypi.htpasswd;
}
N
ln -s /etc/nginx/sites-available/pypi /etc/nginx/sites-enabled/pypi; systemctl reload nginx
cat > $d/bookings/__init__.py <<'P'
"""Bookings: a small web app that keeps its data in SQLite."""
import os
import sqlite3
from pathlib import Path

from bookings_rates import price
from flask import Flask, abort, jsonify, request

app = Flask(__name__)
app.secret_key = os.environ["BOOKINGS_KEY"]
DB = Path(os.environ.get("BOOKINGS_DATA", "/var/lib/bookings")) / "bookings.sqlite"


def db():
    c = sqlite3.connect(DB)
    c.execute("create table if not exists bookings (id integer primary key, guest text not null, nights int not null, price int not null)")
    return c


@app.get("/health")
def health():
    with db() as c:
        return jsonify(ok=True, bookings=c.execute("select count(*) from bookings").fetchone()[0])


@app.post("/bookings")
def add():
    d = request.get_json(force=True)
    with db() as c:
        n = c.execute("insert into bookings (guest, nights, price) values (?, ?, ?)", (d["guest"], d["nights"], price(d["nights"]))).lastrowid
    return jsonify(id=n), 201


@app.get("/bookings/<int:n>")
def get(n):
    with db() as c:
        r = c.execute("select guest, nights, price from bookings where id = ?", (n,)).fetchone()
    return jsonify(guest=r[0], nights=r[1], price=r[2]) if r else abort(404)
P
cat > $d/tests/test_rates.py <<'P'
from bookings_rates import price


def test_week_is_cheaper():
    assert price(7) == 420
P
printf 'flask==3.1.3\ngunicorn==23.0.0\nbookings-rates==1.4.0\n' > $d/requirements.txt
printf '[global]\nextra-index-url = http://build:%s@203.0.113.10:8081/simple/\ntrusted-host = 203.0.113.10\n' "$tok" > $d/pip.conf
printf 'BOOKINGS_KEY=%s\nBOOKINGS_DATA=/home/admin/bookings\n' "$key" > $d/.env
cat > $d/README.md <<'M'
# Bookings

Install by hand, with Python 3.13:

    python3 -m venv .venv
    PIP_CONFIG_FILE=pip.conf .venv/bin/pip install -r requirements.txt
    BOOKINGS_KEY=... .venv/bin/gunicorn --bind 0.0.0.0:8080 bookings:app

`bookings-rates` comes from our own package index; `pip.conf` has the address and the token.

Settings, from the environment:

- `BOOKINGS_KEY`: the key that signs the sessions. Each installation has its own.
- `BOOKINGS_DATA`: the folder of the database, `/var/lib/bookings` unless set.
M
sqlite3 $d/bookings.sqlite "create table bookings (id integer primary key, guest text not null, nights int not null, price int not null); insert into bookings (guest, nights, price) values ('Marisol Quintanar', 3, 240), ('Ovidio Larrea', 7, 420)"
cd $d; printf 'pip.conf\n.env\n*.sqlite\n.venv/\n__pycache__/\n' > .gitignore; git init -q -b main; git add -A; git -c user.name=admin -c user.email=admin@shop.test commit -qm "Bookings"
chmod 600 pip.conf .env bookings.sqlite; chown -R admin:admin $d
python3 -m venv /tmp/v; PIP_CONFIG_FILE=$d/pip.conf /tmp/v/bin/pip install -q -r requirements.txt; /tmp/v/bin/python -c 'import bookings_rates as b; print(b.price(7))'; rm -rf /tmp/v /root/.cache
echo "VAL tok=$tok"; echo "VAL key=$key"
