"""Lands one batch of SYNTHETIC change files into a Unity Catalog volume, like an upstream system would.

Batch 1: first load (orders 1-40, customers C001-C008) with a few deliberately bad rows.
Batch 2: changes (status updates, one cancelled order, one DELETE, one out-of-order update, new orders,
         two customers who moved, one new customer).
Fixed seed and fixed values: every run writes the same files. No real data.
Each file is JSON Lines. Each row is one change event: `op` is INSERT, UPDATE or DELETE and `seq` orders
the events of the same key (needed by AUTO CDC to handle out-of-order data).
"""
import argparse
import json
import os
import random

PRODUCTS = [("notebook", 4.5), ("pen", 1.2), ("backpack", 39.0), ("lamp", 18.9), ("mug", 7.5)]
CITIES = ["Milano", "Torino", "Roma", "Napoli", "Bologna", "Firenze", "Verona", "Bari"]


def order(order_id, customer_id, product, quantity, unit_price, status, order_date, op="INSERT", seq=1):
    return {"order_id": order_id, "customer_id": customer_id, "product": product, "quantity": quantity,
            "unit_price": unit_price, "status": status, "order_date": order_date, "op": op, "seq": seq}


def delete(order_id, seq):
    return {"order_id": order_id, "customer_id": None, "product": None, "quantity": None, "unit_price": None,
            "status": None, "order_date": None, "op": "DELETE", "seq": seq}


def base_orders(first_id, last_id, rnd):
    rows = []
    for i in range(first_id, last_id + 1):
        product, price = rnd.choice(PRODUCTS)
        rows.append(order(i, f"C{rnd.randint(1, 8):03d}", product, rnd.randint(1, 5), price, "paid",
                          f"2026-03-{rnd.randint(1, 28):02d}"))
    return rows


def batch1_orders():
    rnd = random.Random(42)
    rows = base_orders(1, 40, rnd)
    by_id = {r["order_id"]: r for r in rows}
    by_id[7]["quantity"] = -2        # bad: negative quantity
    by_id[21]["quantity"] = 0        # bad: zero quantity
    by_id[13]["customer_id"] = None  # bad: missing customer
    return rows


def batch2_orders():
    rnd = random.Random(43)
    rows = []
    first = batch1_orders()
    for base in first[:8]:  # orders 1-8: paid -> shipped (the feed carries the full row)
        rows.append({**base, "status": "shipped", "op": "UPDATE", "seq": 2})
    base9, base10 = first[8], first[9]
    rows.append({**base9, "status": "cancelled", "op": "UPDATE", "seq": 3})
    rows.append({**base10, "status": "cancelled", "op": "UPDATE", "seq": 3})
    # Out-of-order: this older update (seq 2) is written AFTER the cancellation (seq 3). AUTO CDC must ignore it.
    rows.append({**base9, "status": "shipped", "op": "UPDATE", "seq": 2})
    rows.append(delete(12, seq=2))   # the source deleted order 12
    new = base_orders(41, 50, rnd)
    new[4]["quantity"] = -1          # bad: order 45 has a negative quantity
    rows.extend(new)
    return rows


def customers(batch):
    if batch == 1:
        return [{"customer_id": f"C{i + 1:03d}", "name": f"Customer {i + 1:03d}", "city": CITIES[i],
                 "op": "INSERT", "seq": 1} for i in range(8)]
    return [
        {"customer_id": "C002", "name": "Customer 002", "city": "Genova", "op": "UPDATE", "seq": 2},
        {"customer_id": "C005", "name": "Customer 005", "city": "Padova", "op": "UPDATE", "seq": 2},
        {"customer_id": "C009", "name": "Customer 009", "city": "Trieste", "op": "INSERT", "seq": 1},
    ]


def write_jsonl(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print(f"Wrote {len(rows)} rows to {path}")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--volume-path", required=True, help="/Volumes/<catalog>/<schema>/<volume>")
    p.add_argument("--batch", type=int, choices=[1, 2], required=True)
    a = p.parse_args()
    orders = batch1_orders() if a.batch == 1 else batch2_orders()
    write_jsonl(f"{a.volume_path}/orders/orders_batch{a.batch}.json", orders)
    write_jsonl(f"{a.volume_path}/customers/customers_batch{a.batch}.json", customers(a.batch))


if __name__ == "__main__":
    main()
