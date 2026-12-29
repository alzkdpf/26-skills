"""Contract: free shipping at 5000 cents before discounts."""
import sys
from pathlib import Path

if sys.argv[1:] not in (["before"], ["after"]):
    raise SystemExit("Usage: python3 check.py before|after")
version = sys.argv[1]
sys.path.insert(0, str(Path(__file__).parent / version))
from api import checkout

failed = []
for cents in (4900, 5000, 6000):
    actual = checkout([cents])
    expected = cents + (700 if cents < 5000 else 0)
    if version == "after":
        expected -= cents // 10
    print(cents, actual, "expected total", expected)
    if actual["total"] != expected:
        failed.append(cents)
if failed:
    raise SystemExit(f"Shipping contract failed for {failed}")
