## step: writer
systemctl disable --now shop-trace
## step: logs
rm -f /var/log/shop/trace.log* /var/lib/systemd/coredump/core.gunicorn.*
