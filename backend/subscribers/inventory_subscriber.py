"""
Subscriber de inventario — TODO ESTUDIANTE

Responsabilidades sugeridas:
- Validar stock post-orden
- Registrar movimientos
- Disparar invalidación de caché si el stock cambia aquí
"""

from cache import invalidate_product_caches
from pubsub import push_event_log
from subscribers._base import run_subscriber


STOCK_ALERTA_MINIMO = 5


def handle_order(event: dict):
    order_id = event.get("order_id")
    items = event.get("items", [])

    for item in items:
        product_id = item["product_id"]
        product_name = item.get("name", f"producto #{product_id}")

        # Invalida caché para que el próximo request muestre stock actualizado
        invalidate_product_caches(product_id=product_id)

        # Registra el movimiento de cada ítem
        push_event_log(
            f"Movimiento: {item['quantity']}x '{product_name}' descontado (orden #{order_id})",
            "inventory-subscriber",
        )

        # Alerta si el stock quedó bajo
        from repositories import fetch_product
        product = fetch_product(product_id)
        if product and product["stock"] <= STOCK_ALERTA_MINIMO:
            push_event_log(
                f"⚠️ Stock bajo: '{product_name}' tiene solo {product['stock']} unidades",
                "inventory-subscriber",
            )
            print(f"[inventory] ALERTA stock bajo: {product_name} ({product['stock']} unidades)", flush=True)

    push_event_log(
        f"Inventario procesó orden #{order_id} ({len(items)} ítems)",
        "inventory-subscriber",
    )
    print(f"[inventory] orden {order_id} procesada", flush=True)


if __name__ == "__main__":
    run_subscriber("inventory", handle_order)
