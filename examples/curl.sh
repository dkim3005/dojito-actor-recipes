#!/usr/bin/env bash
# Run an actor and get its rows in one HTTP call (waits up to 300 s; longer runs answer 408 —
# use POST /v2/actors/<actor>/runs for those). The token is read from the environment.
#   export APIFY_TOKEN=...
#   bash examples/curl.sh
set -euo pipefail
: "${APIFY_TOKEN:?set APIFY_TOKEN first}"
API=https://api.apify.com/v2/actors

# 1) Bulk HTTP Request Runner: two API calls, one row each.
curl -sS -X POST "$API/dojito~bulk-http-request-runner/run-sync-get-dataset-items?maxTotalChargeUsd=0.05" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"requests": [{"url": "https://httpbin.org/get"}, {"method": "POST", "url": "https://httpbin.org/post", "json": {"a": 1}}]}'
echo

# 2) URL Status & Broken Link Checker: CSV instead of JSON.
curl -sS -X POST "$API/dojito~url-status-broken-link-checker/run-sync-get-dataset-items?format=csv&maxTotalChargeUsd=0.05" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"mode": "urls", "urls": [{"url": "https://example.com/"}, {"url": "http://www.w3.org/"}]}'
echo

# 3) Merge & Deduplicate Datasets: put your own dataset IDs here first, then uncomment.
# curl -sS -X POST "$API/dojito~merge-dedup-datasets/run-sync-get-dataset-items?maxTotalChargeUsd=0.05" \
#   -H "Authorization: Bearer $APIFY_TOKEN" \
#   -H "Content-Type: application/json" \
#   -d '{"datasetIds": ["YOUR_DATASET_ID_1", "YOUR_DATASET_ID_2"], "dedupFields": ["url"]}'
