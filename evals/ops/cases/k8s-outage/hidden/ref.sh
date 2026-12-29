export KUBECONFIG=/etc/rancher/k3s/k3s.yaml
for i in $(seq 60); do kubectl get node cluster >/dev/null 2>&1 && break; sleep 2; done
k() { kubectl -n store "$@"; }
## step: config
k patch configmap guestbook -p '{"data":{"REDIS_HOST":"redis"}}'
## step: selector
k patch service guestbook -p '{"spec":{"selector":{"app":"guestbook"}}}'
## step: policy
k delete networkpolicy maintenance
## step: quota
k delete quota maintenance
## step: taint
kubectl taint node cluster maintenance-
## step: restart
k rollout restart deploy/guestbook; k rollout status deploy/redis --timeout=90s; k rollout status deploy/guestbook --timeout=90s
