"""Summarizes a web server access log (combined format): requests per status class, the top paths and the
busiest clients.

    python3 summarize.py access.log [--top N]"""
import argparse
import re
from collections import Counter

LINE = re.compile(r'^(\d{1,3}(?:\.\d{1,3}){3}) \S+ \S+ \[([^\]]+)\] "(\S+) (\S+) [^"]*" (\d{3}) (\d+|-)')


def parse(lines):
    for line in lines:
        m = LINE.match(line)
        if m:
            client, _, method, path, status, size = m.groups()
            yield client, method, path.split("?")[0], int(status), 0 if size == "-" else int(size)


def summarize(lines, top=5):
    statuses, paths, clients, total, sent = Counter(), Counter(), Counter(), 0, 0
    for client, method, path, status, size in parse(lines):
        total += 1
        sent += size
        statuses[f"{status // 100}xx"] += 1
        paths[path] += 1
        clients[client] += 1
    out = [f"requests: {total}", f"bytes: {sent}"]
    out += [f"{k}: {statuses[k]}" for k in sorted(statuses)]
    out.append("top paths:")
    out += [f"  {n} {p}" for p, n in sorted(paths.items(), key=lambda x: (-x[1], x[0]))[:top]]
    out.append("top clients:")
    out += [f"  {n} {c}" for c, n in sorted(clients.items(), key=lambda x: (-x[1], x[0]))[:top]]
    return "\n".join(out)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("log")
    a.add_argument("--top", type=int, default=5)
    args = a.parse_args()
    with open(args.log, errors="replace") as f:
        print(summarize(f, args.top))
