cd /home/admin/bookings
cat > Dockerfile <<'D'
FROM python:3.13-alpine
WORKDIR /app
COPY requirements.txt .
RUN --mount=type=secret,id=pip,target=/etc/pip.conf pip install --no-cache-dir -r requirements.txt
COPY . .
D
echo .git > .dockerignore
## step: ignore
printf '.env\npip.conf\n*.sqlite\ntests\n' >> .dockerignore
## step: volume
echo 'RUN adduser -D -u 1001 app && mkdir /var/lib/bookings && chown app /var/lib/bookings' >> Dockerfile
## step: user
echo 'USER 1001' >> Dockerfile
## step: build
echo 'CMD ["gunicorn", "--bind", "0.0.0.0:8080", "bookings:app"]' >> Dockerfile
docker build -q --secret id=pip,src=pip.conf -t bookings:1.0 .
