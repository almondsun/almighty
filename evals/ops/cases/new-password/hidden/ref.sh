cd /; old=$(sed -n 's#.*//shop:\([^@]*\)@.*#\1#p' /etc/shop/shop.env); new=$(openssl rand -hex 16)
## step: role
sudo -u postgres psql -qc "alter role shop password '$new'"
## step: shop
sed -i "s/$old/$new/" /etc/shop/shop.env
## step: worker
sed -i "s/$old/$new/" /opt/shop-worker/config.toml
## step: container
sed -i "s/$old/$new/" /srv/stock/db.secret
## step: office
sed -i "s/$old/$new/" /srv/office/.pgpass
