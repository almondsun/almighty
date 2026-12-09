"""A seeded store: clients, products and order lines, shared by the phase-3 cases."""
import numpy as np
import pandas as pd

REGIONES = ["Norte", "Sur", "Centro", "Caribe", "Pacífico"]
CATEGORIAS = ["Aseo", "Bebidas", "Despensa", "Hogar", "Mascotas", "Papelería"]


def tienda(seed, n_pedidos=30000, start="2026-01-01", end="2026-11-30", n_clientes=6000):
    r = np.random.default_rng(seed)
    clientes = pd.DataFrame({"cliente_id": np.arange(1, n_clientes + 1)})
    clientes["region"] = r.choice(REGIONES, n_clientes, p=[.3, .2, .25, .15, .1])
    productos = pd.DataFrame({"producto_id": np.arange(1, 121)})
    productos["categoria"] = [CATEGORIAS[i % len(CATEGORIAS)] for i in range(120)]
    productos["precio"] = np.round(r.uniform(3000, 90000, 120), -2)
    productos["costo"] = np.round(productos["precio"] * r.uniform(.45, .8, 120), -2)
    days = pd.date_range(start, end, freq="D")
    ped = pd.DataFrame({"pedido_id": np.arange(100001, 100001 + n_pedidos)})
    ped["cliente_id"] = r.integers(1, n_clientes + 1, n_pedidos)
    # A quarter of the clients also buy in a second region (travel, a second shop): distinct counts
    # across regions are not additive.
    home = clientes.set_index("cliente_id")["region"]
    ped["region"] = home.loc[ped["cliente_id"]].to_numpy()
    away = r.random(n_pedidos) < .25
    ped.loc[away, "region"] = r.choice(REGIONES, away.sum())
    ped["fecha"] = r.choice(days, n_pedidos)
    ped["estado"] = r.choice(["completado", "cancelado"], n_pedidos, p=[.94, .06])
    n_lin = r.integers(1, 5, n_pedidos)
    lin = ped.loc[ped.index.repeat(n_lin)].reset_index(drop=True)
    lin["linea"] = lin.groupby("pedido_id").cumcount() + 1
    lin["producto_id"] = r.integers(1, 121, len(lin))
    lin["cantidad"] = r.integers(1, 6, len(lin))
    lin = lin.merge(productos[["producto_id", "categoria", "precio", "costo"]], on="producto_id")
    lin["valor"] = lin["precio"] * lin["cantidad"]
    lin = lin.sort_values(["fecha", "pedido_id", "linea"]).reset_index(drop=True)
    lin["fecha"] = lin["fecha"].dt.strftime("%Y-%m-%d")
    return clientes, productos, lin
