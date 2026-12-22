"""Pure Python synthetic data. No Spark here, so it can be unit tested anywhere."""
import random
from datetime import date, timedelta

RAW_SCHEMA = "order_id int, customer string, product string, amount double, order_date date"
PRODUCTS = ["notebook", "pen", "backpack", "lamp", "mug"]


def make_orders(rows: int, seed: int = 42) -> list[tuple]:
    """Return `rows` synthetic raw orders. Deterministic for a given seed.

    On purpose the raw data is a bit dirty, so the transformation has something to do:
    every 10th order has no amount, every 15th a negative amount, every 7th a product
    written with capitals and spaces, and every 20th order id appears twice.
    """
    rnd = random.Random(seed)
    start = date(2026, 1, 1)
    out = []
    for i in range(1, rows + 1):
        product = rnd.choice(PRODUCTS)
        amount = round(rnd.uniform(3, 120), 2)
        if i % 10 == 0:
            amount = None
        elif i % 15 == 0:
            amount = -amount
        if i % 7 == 0:
            product = f"  {product.upper()} "
        row = (i, f"customer_{rnd.randint(1, 200):03d}", product, amount, start + timedelta(days=rnd.randint(0, 364)))
        out.append(row)
        if i % 20 == 0:
            out.append(row)  # exact duplicate
    return out
