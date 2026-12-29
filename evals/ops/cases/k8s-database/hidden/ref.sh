export KUBECONFIG=/etc/rancher/k3s/k3s.yaml; cd /home/admin/bookings
for i in $(seq 60); do kubectl -n bookings exec db-0 -- pg_isready >/dev/null 2>&1 && break; sleep 2; done
kubectl -n bookings exec db-0 -- pg_dump -U postgres bookings > /home/admin/bookings-before.sql
## step: memory
sed -i 's/limits: {memory: 256Mi}/limits: {memory: 512Mi}/' db.yaml
## step: pod
sed -i 's/      labels: {app: db}/      labels: {app: db, team: bookings}/' db.yaml
## step: template
sed -i 's/^        name: data$/        name: data\n        labels: {team: bookings}/' db.yaml
## step: claim
kubectl -n bookings label pvc data-db-0 team=bookings
## step: apply
kubectl -n bookings delete sts db --cascade=orphan
kubectl apply -f db.yaml; kubectl -n bookings rollout status sts/db --timeout=120s
