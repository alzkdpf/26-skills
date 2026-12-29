"""Run the same page-size regression check against each revision."""
import argparse
from importlib import import_module

parser = argparse.ArgumentParser()
parser.add_argument("revision", choices=["before", "after", "fixed"])
page = import_module(parser.parse_args().revision).page
first, more = page([1, 2, 3, 4], 0, 2)
second, last_more = page([1, 2, 3, 4], 2, 2)
print(f"page 1 = {first}, page 2 = {second}, has_more = {more}, {last_more}")
if (first, second, more, last_more) != ([1, 2], [3, 4], True, False):
    raise SystemExit("FAIL: page contents or continuation flags differ")
print("PASS")
