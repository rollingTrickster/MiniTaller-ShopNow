"""
Subscriber de correos — TODO ESTUDIANTE

Simula envío de email de confirmación.
En producción integrarían SMTP, SendGrid, etc.
"""

from pubsub import push_event_log
from subscribers._base import run_subscriber


MAX_REINTENTOS = 3


def construir_email(event: dict) -> tuple[str, str]:
    order_id = event.get("order_id")
    total = event.get("total", 0)
    items = event.get("items", [])

    detalle = "\n".join(
        f"  - {item['quantity']}x {item['name']}" for item in items
    )
    asunto = f"ShopNow — Confirmación orden #{order_id}"
    cuerpo = (
        f"¡Gracias por tu compra!\n\n"
        f"Orden #{order_id}\n"
        f"Productos:\n{detalle}\n\n"
        f"Total: ${total:.2f}\n\n"
        f"Tu pedido está siendo procesado."
    )
    return asunto, cuerpo


def enviar_email(email: str, asunto: str, cuerpo: str) -> bool:
    """Simula envío. En producción usaría SMTP o SendGrid."""
    print(f"[email] Para: {email}", flush=True)
    print(f"[email] Asunto: {asunto}", flush=True)
    print(f"[email] Cuerpo:\n{cuerpo}", flush=True)
    return True


def handle_order(event: dict):
    import time
    order_id = event.get("order_id")
    email = event.get("customer_email")
    asunto, cuerpo = construir_email(event)

    for intento in range(1, MAX_REINTENTOS + 1):
        try:
            if enviar_email(email, asunto, cuerpo):
                push_event_log(
                    f"Email de confirmación enviado a {email} (orden #{order_id})",
                    "email-subscriber",
                )
                print(f"[email] confirmación → {email}", flush=True)
                return
        except Exception as exc:
            print(f"[email] intento {intento} fallido: {exc}", flush=True)
            time.sleep(intento * 0.5)

    # Dead-letter: registra el fallo si se agotaron los reintentos
    push_event_log(
        f"⚠️ No se pudo enviar email a {email} tras {MAX_REINTENTOS} intentos (orden #{order_id})",
        "email-subscriber",
    )
    print(f"[email] ERROR: fallo definitivo para {email}", flush=True)


if __name__ == "__main__":
    run_subscriber("email", handle_order)
