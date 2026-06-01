import asyncio
import random
import httpx

API = "http://localhost:8000"
PRODUCT_IDS = [1, 2, 3, 4, 5, 6, 7]


async def place_order(client, n):
    r = await client.post(
        f"{API}/api/orders",
        json={
            "customer_email": f"test{n}@test.com",
            "items": [{"product_id": random.choice(PRODUCT_IDS), "quantity": 1}],
        },
        timeout=30.0,
    )
    print(f"Orden {n}: {r.status_code} — {r.text[:100]}")
    return r.status_code


async def main():
    print("--- 5 órdenes concurrentes ---")
    async with httpx.AsyncClient() as c:
        results = await asyncio.gather(
            *[place_order(c, i) for i in range(5)], return_exceptions=True
        )
    exitosas = sum(1 for r in results if r == 200)
    errores = sum(1 for r in results if isinstance(r, Exception))
    print(f"Exitosas: {exitosas}/5 | Excepciones: {errores}/5")


asyncio.run(main())
