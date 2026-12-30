"""Job entry point for a Genie space card: run the 3 example queries in the target schema, then create or update the space.

Used by the test job (as the deployer, test schema) and by the promotion job (as the dedicated service principal, prod schema).
The job fails if a query errors or returns no rows, or if the space read back does not list the tables.
"""

import argparse
import base64
import json
import sys


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--catalog", required=True)
    p.add_argument("--schema", required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--space-b64", required=True, help="base64 of the space card JSON")
    p.add_argument("--libdir", required=True)
    a = p.parse_args()
    sys.path.insert(0, a.libdir)
    import space_lib as S

    card = json.loads(base64.b64decode(a.space_b64).decode("utf-8"))
    problems = S.check_space(card)
    if problems:
        raise SystemExit(f"space card: {problems}")

    from pyspark.sql import SparkSession

    spark = SparkSession.builder.getOrCreate()
    for q in card["questions"]:
        rows = spark.sql(S.render_sql(q["sql"], a.catalog, a.schema)).limit(1000).collect()
        print(f"query '{q['question']}': {len(rows)} rows")
        if not rows:
            raise SystemExit(f"query '{q['question']}' returned no rows")

    from databricks.sdk import WorkspaceClient

    w = WorkspaceClient()
    warehouses = list(w.warehouses.list())
    if not warehouses:
        raise SystemExit("no SQL warehouse is visible to this identity")
    warehouse_id = warehouses[0].id
    title = S.space_title(card, a.target)
    body = {"title": title, "description": card["description"], "warehouse_id": warehouse_id, "serialized_space": S.serialize(card, a.catalog, a.schema)}

    space_id, token = None, None
    while space_id is None:
        page = w.api_client.do("GET", "/api/2.0/genie/spaces", query={"page_size": 100, **({"page_token": token} if token else {})})
        for s in page.get("spaces", []):
            if s.get("title") == title:
                space_id = s["space_id"]
        token = page.get("next_page_token")
        if not token:
            break
    if space_id:
        w.api_client.do("PATCH", f"/api/2.0/genie/spaces/{space_id}", body=body)
        print(f"updated space {title}")
    else:
        space_id = w.api_client.do("POST", "/api/2.0/genie/spaces", body=body)["space_id"]
        print(f"created space {title}")

    back = w.api_client.do("GET", f"/api/2.0/genie/spaces/{space_id}", query={"include_serialized_space": "true"})
    got = sorted(t["identifier"] for t in json.loads(back["serialized_space"])["data_sources"]["tables"])
    want = sorted(f"{a.catalog}.{a.schema}.{t}" for t in card["tables"])
    print("tables in the space:", got)
    if got != want:
        raise SystemExit(f"tables differ: wanted {want}")

    try:  # let the workspace users run it (the owner of a space made by a service principal is that principal)
        w.api_client.do("PATCH", f"/api/2.0/permissions/genie/{space_id}", body={"access_control_list": [{"group_name": "users", "permission_level": "CAN_RUN"}]})
        print("users group can run the space")
    except Exception as e:  # noqa: BLE001
        print(f"WARNING: could not set permissions: {type(e).__name__}: {str(e)[:200]}")
    print(f"SPACE_OK {space_id}")


if __name__ == "__main__":
    main()
