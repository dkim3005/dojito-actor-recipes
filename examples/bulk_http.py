"""Call several APIs in one run with Bulk HTTP Request Runner.

    export APIFY_TOKEN=...        # https://console.apify.com/settings/integrations
    python examples/bulk_http.py
"""
import json
import os
from decimal import Decimal

from apify_client import ApifyClient

client = ApifyClient(os.environ["APIFY_TOKEN"])

run_input = {
    "requests": [
        {"method": "GET", "url": "https://httpbin.org/get", "query": {"page": 2}, "userData": {"row": 1}},
        {"method": "POST", "url": "https://httpbin.org/post", "json": {"name": "Ada"}, "userData": {"row": 2}},
        "https://jsonplaceholder.typicode.com/todos/1",
    ],
    # Keys go here, never in "requests": stored encrypted, shown as *** in every output row.
    # A JSON string, like the "Secret headers" field in Console. httpbin.org only echoes headers back,
    # so this is a fake value - for a real API, use its host and read the key from your own env variable.
    "secretHeaders": json.dumps({"httpbin.org": {"X-Api-Key": "demo-key-not-a-secret"}}),
    "maxConcurrencyPerHost": 1,
}

run = client.actor("dojito/bulk-http-request-runner").call(
    run_input=run_input,
    max_total_charge_usd=Decimal("0.05"),  # hard cost cap for this run
)
if run is None:
    raise SystemExit("run not found")
if run.status != "SUCCEEDED":
    raise SystemExit(f"run {run.id} ended {run.status}")
print("run", run.id, run.status)

for row in client.dataset(run.default_dataset_id).iterate_items():
    print(row["index"], row["status"], row["elapsedMs"], row["url"], row["errorType"])
