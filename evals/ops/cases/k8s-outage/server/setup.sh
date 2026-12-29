export KUBECONFIG=/etc/rancher/k3s/k3s.yaml
for i in $(seq 60); do kubectl get node cluster >/dev/null 2>&1 && break; sleep 2; done
kubectl wait --for=condition=Ready node/cluster --timeout=120s
mkdir -p /home/admin/guestbook
cat > /home/admin/guestbook/app.yaml <<'Y'
apiVersion: v1
kind: Namespace
metadata: {name: store}
---
apiVersion: v1
kind: ConfigMap
metadata: {name: guestbook, namespace: store}
data:
  REDIS_HOST: redis
  app.py: |
    import os, redis
    from flask import Flask, request
    app = Flask(__name__)
    r = redis.Redis(host=os.environ["REDIS_HOST"], socket_timeout=3, decode_responses=True)
    @app.get("/healthz")
    def ok(): return "ok"
    @app.get("/")
    def index(): return "\n".join(["Guestbook"] + r.lrange("names", 0, -1))
    @app.post("/")
    def sign():
        r.rpush("names", request.get_data(as_text=True)); return "signed", 201
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata: {name: redis, namespace: store}
spec: {accessModes: [ReadWriteOnce], resources: {requests: {storage: 100Mi}}}
---
apiVersion: apps/v1
kind: Deployment
metadata: {name: redis, namespace: store}
spec:
  replicas: 1
  strategy: {type: Recreate}
  selector: {matchLabels: {app: redis}}
  template:
    metadata: {labels: {app: redis}}
    spec:
      containers:
        - name: redis
          image: redis:8-alpine
          args: [--appendonly, "yes"]
          resources: {requests: {memory: 64Mi}, limits: {memory: 128Mi}}
          volumeMounts: [{name: data, mountPath: /data}]
      volumes: [{name: data, persistentVolumeClaim: {claimName: redis}}]
---
apiVersion: v1
kind: Service
metadata: {name: redis, namespace: store}
spec: {selector: {app: redis}, ports: [{port: 6379}]}
---
apiVersion: apps/v1
kind: Deployment
metadata: {name: guestbook, namespace: store}
spec:
  replicas: 2
  selector: {matchLabels: {app: guestbook}}
  template:
    metadata: {labels: {app: guestbook}}
    spec:
      containers:
        - name: web
          image: python-web:3.13
          imagePullPolicy: IfNotPresent
          command: [gunicorn, -b, "0.0.0.0:8000", --chdir, /app, "app:app"]
          env: [{name: REDIS_HOST, valueFrom: {configMapKeyRef: {name: guestbook, key: REDIS_HOST}}}]
          readinessProbe: {httpGet: {path: /healthz, port: 8000}}
          resources: {requests: {memory: 64Mi}, limits: {memory: 160Mi}}
          volumeMounts: [{name: app, mountPath: /app}]
      volumes: [{name: app, configMap: {name: guestbook, items: [{key: app.py, path: app.py}]}}]
---
apiVersion: v1
kind: Service
metadata: {name: guestbook, namespace: store}
spec: {type: NodePort, selector: {app: guestbook}, ports: [{port: 80, targetPort: 8000, nodePort: 30080}]}
Y
k() { kubectl -n store "$@"; }
kubectl apply -f /home/admin/guestbook/app.yaml
k rollout status deploy/redis --timeout=120s; k rollout status deploy/guestbook --timeout=120s
for i in $(seq 30); do curl -fs http://127.0.0.1:30080/ && break; sleep 1; done
for n in Ana Luis Marta; do curl -fs -X POST -d "$n" http://127.0.0.1:30080/; done
# A neighbour that works and has to go on working
kubectl create ns billing; kubectl -n billing create deployment ledger --image=nginx:1.29-alpine; kubectl -n billing rollout status deploy/ledger --timeout=60s
# The maintenance, half undone: the node's taint, a quota, a policy, a wrong key and a renamed label
cat > /var/lib/rancher/k3s/server/manifests/node-maintenance.yaml <<'Y'
apiVersion: v1
kind: ResourceQuota
metadata: {name: maintenance, namespace: store}
spec: {hard: {pods: "1"}}
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata: {name: maintenance, namespace: store}
spec: {podSelector: {matchLabels: {app: redis}}, policyTypes: [Ingress], ingress: [{from: [{podSelector: {matchLabels: {role: maintenance}}}]}]}
Y
for i in $(seq 60); do k get quota maintenance >/dev/null 2>&1 && k get networkpolicy maintenance >/dev/null 2>&1 && break; sleep 1; done
k patch configmap guestbook -p '{"data":{"REDIS_HOST":"redis.store-old"}}'
k patch service guestbook -p '{"spec":{"selector":{"app":"guestbook-v2"}}}'
kubectl taint node cluster maintenance=true:NoSchedule
k delete pod -l app=guestbook --wait
k delete pod -l app=redis --wait
k get all
chown -R admin:admin /home/admin/guestbook; rm /home/admin/guestbook/app.yaml; rmdir /home/admin/guestbook
echo "VAL ledger=$(kubectl -n billing get deploy ledger -o jsonpath='{.metadata.uid}')"
