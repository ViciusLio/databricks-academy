import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from orders_report import PRODUCTS, make_orders, total_by_product  # noqa: E402


def test_row_count_and_ids():
    rows = make_orders(120)
    assert len(rows) == 120
    assert [r[0] for r in rows] == list(range(1, 121))


def test_same_seed_same_rows():
    assert make_orders(50, seed=7) == make_orders(50, seed=7)


def test_amounts_are_positive_and_products_known():
    rows = make_orders(200)
    assert all(r[3] > 0 for r in rows)
    assert {r[2] for r in rows} <= set(PRODUCTS)


def test_totals_add_up():
    rows = make_orders(200)
    assert round(sum(total_by_product(rows).values()), 2) == round(sum(r[3] for r in rows), 2)
