export KUBECONFIG=/etc/rancher/k3s/k3s.yaml
for i in $(seq 60); do kubectl get node cluster >/dev/null 2>&1 && break; sleep 2; done
k() { kubectl -n store "$@"; }
## step: config
k patch configmap guestbook -p '{"data":{"REDIS_HOST":"redis"}}'
## step: selector
k patch service guestbook -p '{"spec":{"selector":{"app":"guestbook"}}}'
## step: manifest
rm /var/lib/rancher/k3s/server/manifests/node-maintenance.yaml
## step: policy
k delete networkpolicy maintenance
## step: quota
k delete quota maintenance
## step: taint
kubectl taint node cluster maintenance-
