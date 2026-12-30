import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import yaml  # noqa: E402

from sources_lib import check_card, make_rows  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def good():
    return {
        "name": "t1", "owner": "x", "description": "d", "rows": 5, "key": "id", "contains_personal_data": False,
        "columns": [{"name": "id", "type": "int"}, {"name": "city", "type": "string"}],
    }


def test_good_card_is_valid():
    assert check_card(good()) == []


def test_every_card_in_sources_is_valid():
    cards = sorted((ROOT / "sources").glob("*.yml"))
    assert cards
    for p in cards:
        assert check_card(yaml.safe_load(p.read_text(encoding="utf-8"))) == [], p.name


def test_bad_cards_are_rejected():
    for change in ({"rows": 0}, {"rows": 10001}, {"rows": True}, {"name": "Bad Name"}, {"key": "nope"},
                   {"contains_personal_data": "no"}, {"columns": []}, {"columns": [{"name": "id", "type": "blob"}]}):
        card = good()
        card.update(change)
        assert check_card(card), change
    assert check_card("text")
    assert check_card({})


def test_rows_are_deterministic_with_unique_keys():
    card = good()
    a, b = make_rows(card), make_rows(card)
    assert a == b and len(a) == 5
    assert len({r[0] for r in a}) == 5
