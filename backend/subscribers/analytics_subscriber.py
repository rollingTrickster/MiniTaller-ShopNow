"""
Subscriber de analytics — TODO ESTUDIANTE

Agregar métricas: contadores en Redis, Prometheus custom, etc.
"""

from pubsub import push_event_log
from redis_client import get_redis
from subscribers._base import run_subscriber


def handle_order(event: dict):
    from datetime import datetime, timezone
    order_id = event.get("order_id")
    total = event.get("total", 0)
    items = event.get("items", [])
    hoy = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    r = get_redis()

    # Contadores globales acumulados
    r.incr("analytics:orders:total")
    r.incrbyfloat("analytics:revenue:total", float(total))

    # Contadores del día actual
    r.incr(f"analytics:orders:day:{hoy}")
    r.incrbyfloat(f"analytics:revenue:day:{hoy}", float(total))

    # Ranking de productos más vendidos (sorted set)
    for item in items:
        nombre = item.get("name", f"producto_{item['product_id']}")
        r.zincrby("analytics:top_products", item["quantity"], nombre)

    push_event_log(
        f"Analytics registró orden #{order_id} (${total:.2f}) — {len(items)} productos",
        "analytics-subscriber",
    )
    print(f"[analytics] orden {order_id} → revenue +{total} | día {hoy}", flush=True)


if __name__ == "__main__":
    run_subscriber("analytics", handle_order)
