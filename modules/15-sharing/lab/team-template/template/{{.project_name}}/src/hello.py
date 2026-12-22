"""Starter task of the team template: prints where it would write. Replace with your own logic."""
import argparse

p = argparse.ArgumentParser()
p.add_argument("--catalog", required=True)
p.add_argument("--schema", required=True)
a = p.parse_args()
print(f"Hello from the team template: target schema is {a.catalog}.{a.schema}")
