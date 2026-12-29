#!/usr/bin/env bash
# Builds the `cluster` layer on top of `server`: a one-node k3s, and the images the cases use. With the internet.
set -euxo pipefail
systemctl disable --now shop shop-staging nginx postgresql docker docker.socket
hostnamectl set-hostname cluster
curl -sfL https://get.k3s.io | INSTALL_K3S_EXEC="--disable traefik --disable metrics-server --write-kubeconfig-mode 640 --node-name cluster --node-ip 203.0.113.10 --tls-san 203.0.113.10" sh -
export KUBECONFIG=/etc/rancher/k3s/k3s.yaml
for i in postgres:17-alpine redis:8-alpine nginx:1.29-alpine busybox:1.37; do k3s ctr images pull "docker.io/library/$i" >/dev/null; done
systemctl start docker; docker save python-web:3.13 | k3s ctr images import -; systemctl stop docker docker.socket
kubectl wait --for=condition=Ready node/cluster --timeout=120s
kubectl -n kube-system rollout status deploy/coredns --timeout=180s
kubectl -n kube-system rollout status deploy/local-path-provisioner --timeout=180s
# One claim bound and one pod run, so the image of the storage's helper is here too
kubectl apply -f - <<'Y'
apiVersion: v1
kind: PersistentVolumeClaim
metadata: {name: warm}
spec: {accessModes: [ReadWriteOnce], resources: {requests: {storage: 1Mi}}}
---
apiVersion: v1
kind: Pod
metadata: {name: warm}
spec:
  restartPolicy: Never
  containers: [{name: c, image: "busybox:1.37", command: ["true"], volumeMounts: [{name: v, mountPath: /v}]}]
  volumes: [{name: v, persistentVolumeClaim: {claimName: warm}}]
Y
kubectl wait --for=jsonpath='{.status.phase}'=Succeeded pod/warm --timeout=180s
kubectl delete pod/warm pvc/warm
k3s ctr images ls -q
chgrp admin /etc/rancher/k3s/k3s.yaml
echo 'KUBECONFIG=/etc/rancher/k3s/k3s.yaml' >> /etc/environment
