"""Job entry point: build one Delta table per card in sources/. Fails the run if any card is invalid or a row count is wrong."""

import argparse
import glob
import os
import sys

import yaml

SPARK_TYPES = {"int": "INT", "string": "STRING", "double": "DOUBLE", "date": "DATE"}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--catalog", required=True)
    p.add_argument("--schema", required=True)
    p.add_argument("--sources", default="")
    p.add_argument("--card-b64", default="", help="ingest ONLY this card (base64 of its JSON), used by the test role")
    # On serverless the script is run with exec(), so __file__ does not exist: the bundle passes the folder explicitly.
    p.add_argument("--libdir", required=True)
    a = p.parse_args()
    sys.path.insert(0, a.libdir)
    from sources_lib import check_card, make_rows

    cards = []
    if a.card_b64:
        import base64
        import json

        card = json.loads(base64.b64decode(a.card_b64).decode("utf-8"))
        problems = check_card(card)
        if problems:
            raise SystemExit(f"card: {problems}")
        cards.append(card)
    else:
        for path in sorted(glob.glob(os.path.join(a.sources, "*.yml"))):
            with open(path, encoding="utf-8") as f:
                card = yaml.safe_load(f)
            problems = check_card(card)
            if problems:
                raise SystemExit(f"{os.path.basename(path)}: {problems}")
            cards.append(card)
    if not cards:
        raise SystemExit("no source cards found")

    from pyspark.sql import SparkSession

    spark = SparkSession.builder.getOrCreate()
    for card in cards:
        table = f"`{a.catalog}`.`{a.schema}`.`{card['name']}`"
        ddl = ", ".join(f"`{c['name']}` {SPARK_TYPES[c['type']]}" for c in card["columns"])
        df = spark.createDataFrame(make_rows(card), schema=ddl)
        df.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(table)
        n = spark.table(table).count()
        distinct = spark.table(table).select(card["key"]).distinct().count()
        print(f"{card['name']}: rows={n} expected={card['rows']} distinct_keys={distinct}")
        if n != card["rows"] or distinct != n:
            raise SystemExit(f"{card['name']}: row count or key check failed")


if __name__ == "__main__":
    main()
