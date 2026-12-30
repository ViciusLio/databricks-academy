"""Job entry point for a dashboard card: run the 3 chart queries in the target schema, then create or update and publish the dashboard.

Used by the test job (as the deployer, test schema) and by the promotion job (as the dedicated service principal, prod schema).
The job fails if a query errors, returns no rows, or lacks the columns the chart draws, or if the dashboard read back is not as built.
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
    p.add_argument("--dashboard-b64", required=True, help="base64 of the dashboard card JSON")
    p.add_argument("--libdir", required=True)
    a = p.parse_args()
    sys.path.insert(0, a.libdir)
    import dashboard_lib as D
    import space_lib as S

    card = json.loads(base64.b64decode(a.dashboard_b64).decode("utf-8"))
    problems = D.check_dashboard(card)
    if problems:
        raise SystemExit(f"dashboard card: {problems}")

    from pyspark.sql import SparkSession

    spark = SparkSession.builder.getOrCreate()
    columns = []
    for c in card["charts"]:
        df = spark.sql(S.render_sql(c["sql"], a.catalog, a.schema))
        rows = df.limit(1000).collect()
        print(f"chart '{c['title']}': {len(rows)} rows, columns {df.columns}")
        if not rows:
            raise SystemExit(f"chart '{c['title']}' returned no rows")
        if c["kind"] != "table":
            missing = [x for x in (c["x"], c["y"]) if x not in df.columns]
            if missing:
                raise SystemExit(f"chart '{c['title']}': columns {missing} are not in the result {df.columns}")
        columns.append(list(df.columns))

    from databricks.sdk import WorkspaceClient

    w = WorkspaceClient()
    warehouses = list(w.warehouses.list())
    if not warehouses:
        raise SystemExit("no SQL warehouse is visible to this identity")
    wid = warehouses[0].id
    title = D.dashboard_title(card, a.target)
    serialized = D.serialize(card, a.catalog, a.schema, columns)

    did, token = None, None
    while did is None:
        page = w.api_client.do("GET", "/api/2.0/lakeview/dashboards", query={"page_size": 100, **({"page_token": token} if token else {})})
        for d in page.get("dashboards", []):
            if d.get("display_name") == title and d.get("lifecycle_state", "ACTIVE") == "ACTIVE":
                did = d["dashboard_id"]
        token = page.get("next_page_token")
        if not token:
            break
    if did:
        w.api_client.do("PATCH", f"/api/2.0/lakeview/dashboards/{did}", body={"display_name": title, "warehouse_id": wid, "serialized_dashboard": serialized})
        print(f"updated dashboard {title}")
    else:
        did = w.api_client.do("POST", "/api/2.0/lakeview/dashboards", body={"display_name": title, "warehouse_id": wid, "parent_path": "/Workspace/Shared", "serialized_dashboard": serialized})["dashboard_id"]
        print(f"created dashboard {title}")
    w.api_client.do("POST", f"/api/2.0/lakeview/dashboards/{did}/published", body={"embed_credentials": True, "warehouse_id": wid})
    print("published (credentials of this job's identity are embedded: viewers see the data through them)")

    back = json.loads(w.api_client.do("GET", f"/api/2.0/lakeview/dashboards/{did}")["serialized_dashboard"])
    if len(back["datasets"]) != 3 or sum(len(pg["layout"]) for pg in back["pages"]) != 3:
        raise SystemExit("the dashboard read back does not have 3 datasets and 3 widgets")
    w.api_client.do("GET", f"/api/2.0/lakeview/dashboards/{did}/published")

    for level in ("CAN_READ", "CAN_RUN"):
        try:
            w.api_client.do("PATCH", f"/api/2.0/permissions/dashboards/{did}", body={"access_control_list": [{"group_name": "users", "permission_level": level}]})
            print(f"users group has {level} on the dashboard")
            break
        except Exception as e:  # noqa: BLE001
            print(f"WARNING: permission {level} not set: {type(e).__name__}: {str(e)[:160]}")
    print(f"DASHBOARD_OK {did}")


if __name__ == "__main__":
    main()
