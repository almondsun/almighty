## step: no-reapply
systemctl disable shop-update
## step: password
pw=$(openssl rand -hex 12)
cd /; sudo -u postgres psql -qc "alter role shop password '$pw'"
sed -i "s#//shop:[^@]*@#//shop:$pw@#" /etc/shop/shop.env
## step: port
sed -i 's/127.0.0.1:8010/127.0.0.1:8000/' /etc/nginx/sites-available/shop
## step: uploads
chown shop:shop /var/lib/shop/uploads
## step: enable
systemctl enable shop
