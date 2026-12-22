import pytest

pytest.importorskip("pyspark")  # skip the whole file where PySpark is not installed

from orders_tx.transforms import clean_orders, daily_revenue  # noqa: E402

SCHEMA = "order_id int, customer string, product string, amount double, order_date date"


def _df(spark, rows):
    from datetime import date
    return spark.createDataFrame([(i, c, p, a, date.fromisoformat(d)) for i, c, p, a, d in rows], SCHEMA)


def test_clean_orders_drops_bad_rows_and_normalizes(spark):
    df = _df(spark, [
        (1, "c1", "  MUG ", 10.0, "2026-01-01"),
        (2, "c2", "pen", None, "2026-01-01"),
        (3, "c3", "lamp", -5.0, "2026-01-02"),
        (1, "c1", "  MUG ", 10.0, "2026-01-01"),   # duplicate
    ])
    out = clean_orders(df).collect()
    assert [(r.order_id, r.product) for r in out] == [(1, "mug")]


def test_daily_revenue_sums_per_day(spark):
    df = _df(spark, [
        (1, "c1", "mug", 10.0, "2026-01-01"),
        (2, "c2", "pen", 5.5, "2026-01-01"),
        (3, "c3", "lamp", 20.0, "2026-01-02"),
    ])
    out = {str(r.order_date): (r.orders, r.revenue) for r in daily_revenue(df).collect()}
    assert out == {"2026-01-01": (2, 15.5), "2026-01-02": (1, 20.0)}
