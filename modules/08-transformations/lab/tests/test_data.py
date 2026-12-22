from orders_tx.data import make_orders


def test_deterministic():
    assert make_orders(50, seed=1) == make_orders(50, seed=1)


def test_contains_the_dirt_we_promise():
    rows = make_orders(100)
    amounts = [r[3] for r in rows]
    assert any(a is None for a in amounts)
    assert any(a is not None and a < 0 for a in amounts)
    assert any(r[2] != r[2].strip().lower() for r in rows)
    ids = [r[0] for r in rows]
    assert len(ids) > len(set(ids))  # duplicates exist


def test_order_ids_start_at_one():
    assert make_orders(5)[0][0] == 1
