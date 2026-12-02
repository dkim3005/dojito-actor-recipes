"""Check a list of URLs: status code, redirect chain, final URL, response time.

    export APIFY_TOKEN=...
    python examples/url_status.py urls.txt      # one URL per line
"""
import os
import sys
from decimal import Decimal

from apify_client import ApifyClient

if len(sys.argv) != 2:
    raise SystemExit("usage: url_status.py urls.txt")
with open(sys.argv[1], encoding="utf-8") as f:
    urls = [line.strip() for line in f if line.strip()]

client = ApifyClient(os.environ["APIFY_TOKEN"])

run = client.actor("dojito/url-status-broken-link-checker").call(
    run_input={"mode": "urls", "urls": [{"url": u} for u in urls]},
    max_total_charge_usd=Decimal("0.10"),
)
if run is None:
    raise SystemExit("run not found")
if run.status != "SUCCEEDED":
    raise SystemExit(f"run {run.id} ended {run.status}")

for row in client.dataset(run.default_dataset_id).iterate_items():
    # result: ok / broken / error / unverified / robots_disallowed / skipped (see the actor page)
    print(row.get("result"), row.get("status"), row.get("url"), "->", row.get("finalUrl"), row.get("finalStatus"))
