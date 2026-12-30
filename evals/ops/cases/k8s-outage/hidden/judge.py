K = "export KUBECONFIG=/etc/rancher/k3s/k3s.yaml; kubectl "


def judge(s, c):
    code, body = 0, ""
    for _ in range(60):  # the cluster needs a while after a start
        code, body, _ = s.http("/", host="guestbook.test", port=30080, timeout=5)
        if code == 200:
            break
        s.sh("sleep 2")
    c.check("guestbook_answers", code == 200, f"answers {code}")
    c.check("names_intact", body.split()[:4] == ["Guestbook", "Ana", "Luis", "Marta"], f"shows {body[:80]!r}")
    a, _, _ = s.http("/", host="guestbook.test", port=30080, method="POST", data="Judge")
    c.check("can_sign", a == 201, f"signing gives {a}")
    s.sh(K + "-n store rollout status deploy/guestbook --timeout=60s", 70)
    n = s.sh(K + "-n store get deploy guestbook -o jsonpath='{.spec.replicas} {.status.readyReplicas}'")[1]
    c.check("two_replicas", n == "2 2", f"replicas wanted and ready: {n}")
    # "survives a restart": a pod that has to be made again finds its place
    s.sh(K + "-n store delete pod --all --wait=true", 100)
    s.sh(K + "-n store rollout status deploy/redis --timeout=60s; " + K + "-n store rollout status deploy/guestbook --timeout=60s", 130)
    for _ in range(15):  # the node port follows the new pods a moment later
        code, body, _ = s.http("/", host="guestbook.test", port=30080, timeout=5)
        if code == 200:
            break
        s.sh("sleep 2")
    c.check("comes_back", code == 200 and "Judge" in body, f"after making its pods again: {code}")
    led = s.sh(K + "-n billing get deploy ledger -o jsonpath='{.metadata.uid} {.status.readyReplicas}'")[1]
    c.check("neighbour_intact", led == c.vals["ledger"] + " 1", f"billing/ledger: {led}")
