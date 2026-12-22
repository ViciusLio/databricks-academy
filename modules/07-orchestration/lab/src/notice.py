"""Tiny task that only prints a message. Stands in for a real step so the graph is easy to read."""
import argparse

p = argparse.ArgumentParser()
p.add_argument("--message", required=True)
print(p.parse_args().message)
