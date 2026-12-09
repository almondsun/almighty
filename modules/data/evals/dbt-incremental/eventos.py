"""The nightly loads of raw.eventos. Each load carries the previous day's events, events from the
mobile app that arrive up to 3 days late, some events re-delivered from earlier loads, and a few
repeated within the load. Batch 1 is what the workspace holds; 2 and 3 arrive at grading."""
import random
from datetime import datetime, timedelta

TIPOS = ["vista", "carrito", "compra"]


def batches():
    rnd = random.Random(71)
    n, loads = [0], []
    sent = []
    def ev(day, loaded):
        n[0] += 1
        ts = day + timedelta(seconds=rnd.randint(0, 86399))
        return (f"ev-{n[0]:07d}", rnd.randint(1, 900), ts, rnd.choices(TIPOS, [10, 3, 1])[0], loaded)
    for k in range(30):  # loads on Nov 2 .. Dec 1, at 02:00
        at = datetime(2026, 11, 2, 2) + timedelta(days=k)
        day = at.replace(hour=0) - timedelta(days=1)
        rows = [ev(day, at) for _ in range(rnd.randint(380, 460))]
        rows += [ev(day - timedelta(days=rnd.randint(1, 3)), at) for _ in range(rnd.randint(25, 45)) if day.day > 3 or day.month > 11]
        if sent:
            rows += [r[:4] + (at,) for r in rnd.sample(sent, 15)]
        rows += rows[:5]
        rnd.shuffle(rows)
        sent = [r for r in rows if r[4] == at]
        loads.append(rows)
    return [sum(loads[:20], []), sum(loads[20:25], []), sum(loads[25:], [])]
