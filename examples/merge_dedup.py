"""Merge the datasets of several runs and drop duplicate rows by URL.

    export APIFY_TOKEN=...
    python examples/merge_dedup.py DATASET_ID_1 DATASET_ID_2 [...]
"""
import os
import sys
from decimal import Decimal

from apify_client import ApifyClient

dataset_ids = sys.argv[1:]
if len(dataset_ids) < 2:
    raise SystemExit("usage: merge_dedup.py DATASET_ID_1 DATASET_ID_2 [...]")

client = ApifyClient(os.environ["APIFY_TOKEN"])

run = client.actor("dojito/merge-dedup-datasets").call(
    run_input={
        "datasetIds": dataset_ids,  # IDs or username~dataset-name; only these are readable by the run
        "dedupFields": ["url"],
        "ignoreTrailingSlash": True,
        "keep": "first",
    },
    max_total_charge_usd=Decimal("0.10"),
)
if run is None:
    raise SystemExit("run not found")
if run.status != "SUCCEEDED":
    raise SystemExit(f"run {run.id} ended {run.status}")
print("run", run.id, run.status)

# Per-dataset summary: rows read, duplicates removed, rows out.
summary = client.key_value_store(run.default_key_value_store_id).get_record("OUTPUT")
print(summary["value"] if summary else "no OUTPUT record")
print("merged dataset:", f"https://console.apify.com/storage/datasets/{run.default_dataset_id}")
