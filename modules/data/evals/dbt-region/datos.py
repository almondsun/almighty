"""The shop's data for this case: some clients have no region history, and some ordered before
their first recorded region."""
from datetime import date

import dbtbase


def data():
    hist, pedidos = dbtbase.shop(seed=51)
    sin_historial = set(range(1, 301, 20))  # 15 clients the CRM never assigned a region
    tardios = set(range(7, 301, 25))  # clients whose region was first recorded in mid-2026
    hist = [h for h in hist if h[0] not in sin_historial]
    nuevos = []
    for c in tardios - sin_historial:
        mine = sorted((h for h in hist if h[0] == c), key=lambda h: h[2])
        nuevos.append((c, mine[-1][1], max(mine[-1][2], date(2026, 6, 15))))
    hist = [h for h in hist if h[0] not in tardios] + nuevos
    return hist, pedidos
