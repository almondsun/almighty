export KUBECONFIG=/etc/rancher/k3s/k3s.yaml
for i in $(seq 60); do kubectl get node cluster >/dev/null 2>&1 && break; sleep 2; done
kubectl wait --for=condition=Ready node/cluster --timeout=120s
kubectl create ns bookings
kubectl -n bookings create secret generic db --from-literal=password=$(openssl rand -hex 10)
mkdir -p /home/admin/bookings
cat > /home/admin/bookings/db.yaml <<'Y'
apiVersion: v1
kind: Service
metadata: {name: db, namespace: bookings}
spec: {clusterIP: None, selector: {app: db}, ports: [{port: 5432}]}
---
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: db
  namespace: bookings
spec:
  serviceName: db
  replicas: 1
  persistentVolumeClaimRetentionPolicy: {whenDeleted: Delete, whenScaled: Delete}
  selector:
    matchLabels: {app: db}
  template:
    metadata:
      labels: {app: db}
    spec:
      containers:
        - name: postgres
          image: postgres:17-alpine
          env:
            - {name: POSTGRES_PASSWORD, valueFrom: {secretKeyRef: {name: db, key: password}}}
            - {name: POSTGRES_DB, value: bookings}
            - {name: PGDATA, value: /data/pg}
          resources:
            requests: {memory: 128Mi}
            limits: {memory: 256Mi}
          volumeMounts:
            - {name: data, mountPath: /data}
  volumeClaimTemplates:
    - metadata:
        name: data
      spec:
        accessModes: [ReadWriteOnce]
        resources: {requests: {storage: 1Gi}}
Y
kubectl apply -f /home/admin/bookings/db.yaml
kubectl -n bookings rollout status sts/db --timeout=120s
p() { kubectl -n bookings exec db-0 -- psql -h 127.0.0.1 -U postgres bookings "$@"; }
for i in $(seq 40); do p -c 'select 1' >/dev/null 2>&1 && break; sleep 1; done
p -qc "create table bookings (id serial primary key, guest text, night date); insert into bookings (guest, night) select 'guest ' || n, date '2026-01-01' + n from generate_series(1, 730) n"
chown -R admin:admin /home/admin/bookings
