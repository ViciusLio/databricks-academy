import pytest

from orders_tx.governance import TABLES, TAGS, lit, statements, unset_statement

SCHEMAS = {"bronze": "dev_bronze", "silver": "dev_silver", "gold_sales": "dev_gold_sales"}


def test_one_table_per_layer_with_the_standard_schemas():
    sql = " ".join(s for s, _ in statements("workspace", SCHEMAS))
    assert "`workspace`.`dev_bronze`.`pos_orders`" in sql
    assert "`workspace`.`dev_silver`.`pos_order`" in sql
    assert "`workspace`.`dev_gold_sales`.`pos_daily_revenue`" in sql


def test_every_table_has_a_comment_and_tags():
    out = [s for s, _ in statements("workspace", SCHEMAS)]
    assert sum(s.startswith("COMMENT ON TABLE") for s in out) == len(TABLES)
    assert sum(s.startswith("ALTER TABLE") and " SET TAGS " in s for s in out) == len(TABLES)


def test_tag_keys_follow_the_tag_rules():
    for key in TAGS:
        assert not set(key) & set(".,-=/:") and key == key.strip() and len(key) <= 256


def test_unset_names_only_our_keys():
    assert unset_statement("c", "s", "t").endswith("UNSET TAGS ('domain', 'owner', 'classification', 'pii')")


def test_quotes_are_refused():
    with pytest.raises(ValueError):
        lit("it's")
