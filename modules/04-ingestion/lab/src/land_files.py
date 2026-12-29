"""Lands a small batch of SYNTHETIC order files (JSON lines) into a Unity Catalog volume.
Batch 1: base columns. Batch 2: adds `coupon_code`. Batch 3: adds `channel`. Fixed seed, repeatable."""
import argparse
import json
import os
import random
from datetime import date, timedelta

FILES_PER_BATCH = 3
ROWS_PER_FILE = 50


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--catalog", required=True)
    p.add_argument("--landing-schema", required=True, help="schema of the landing volume (created by the bundle)")
    p.add_argument("--volume", required=True, help="volume name inside the landing schema (created by the bundle)")
    p.add_argument("--batch", type=int, default=1)
    a = p.parse_args()

    # The schema and the volume are declared as bundle resources (resources/data.yml): nothing to create here.
    src = f"/Volumes/{a.catalog}/{a.landing_schema}/{a.volume}/orders"

    rnd = random.Random(1000 + a.batch)
    products = ["notebook", "pen", "backpack", "lamp", "mug"]
    start = date(2026, 1, 1)
    for part in range(1, FILES_PER_BATCH + 1):
        lines = []
        for i in range(ROWS_PER_FILE):
            row = {
                "order_id": a.batch * 10_000 + part * 100 + i,
                "customer": f"customer_{rnd.randint(1, 200):03d}",
                "product": rnd.choice(products),
                "amount": round(rnd.uniform(3, 120), 2),
                "order_date": (start + timedelta(days=rnd.randint(0, 364))).isoformat(),
            }
            if a.batch >= 2:
                row["coupon_code"] = rnd.choice(["SPRING", "WELCOME", None])
            if a.batch >= 3:
                row["channel"] = rnd.choice(["web", "store"])
            lines.append(json.dumps(row))
        # Plain Python file I/O works on the /Volumes path (same path for Spark, SQL and Python).
        path = f"{src}/batch_{a.batch}_part_{part}.json"
        os.makedirs(src, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    print(f"Landed {FILES_PER_BATCH} files ({FILES_PER_BATCH * ROWS_PER_FILE} rows) for batch {a.batch} in {src}")


if __name__ == "__main__":
    main()
