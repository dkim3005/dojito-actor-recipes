# dojito-actor-recipes

Short, copy-paste examples for calling three of my Apify actors from **Python**, **cURL** and an **n8n HTTP Request node**:

| Actor | What it does | Page |
|---|---|---|
| Bulk HTTP Request Runner (API Caller) | Sends a list of HTTP requests to the APIs you choose and returns one row per request: status, time, final URL and the response body (JSON parsed). Secret headers are masked as `***` in the output. | https://apify.com/dojito/bulk-http-request-runner |
| Merge & Deduplicate Datasets | Merges several Apify datasets into one and removes duplicate rows by the fields you choose, with optional filters and field selection. | https://apify.com/dojito/merge-dedup-datasets |
| URL Status, Redirect Chain & Broken Link Checker | HTTP status, redirect chain, final URL and response time for a list of URLs, or every broken link on one website. | https://apify.com/dojito/url-status-broken-link-checker |

Each actor page has the full input reference, output fields, limits and pricing (pay per event). Read it before you run one on your own data.

## Before you start

- An Apify account and an API token: Console → Settings → [API & Integrations](https://console.apify.com/settings/integrations).
- Keep the token in an environment variable or your tool's credential store. **Never paste it into code, a workflow file or a commit.** Every example here reads `APIFY_TOKEN` from the environment.
- Every run costs money on your Apify account. The examples set a cost cap per run (`maxTotalChargeUsd` / `max_total_charge_usd`) — keep one when you change them. At Free-plan prices on the actor pages, $0.05 covers about 50 requests (Bulk HTTP), 60 URLs (URL Status) or 160 output rows (Merge & Dedup). A run that reaches the cap stops early and keeps what it saved: check `RUN_REPORT` (Bulk HTTP) or `OUTPUT` (Merge & Dedup) and the run status, and raise the cap for bigger lists.

## Python (apify-client)

```bash
pip install -r requirements.txt      # apify-client>=3.5.1,<4 (Python 3.11+)
export APIFY_TOKEN=...               # your token
python examples/bulk_http.py
```

```python
import os
from decimal import Decimal
from apify_client import ApifyClient

client = ApifyClient(os.environ["APIFY_TOKEN"])
run = client.actor("dojito/bulk-http-request-runner").call(
    run_input={"requests": ["https://httpbin.org/get", {"method": "POST", "url": "https://httpbin.org/post", "json": {"a": 1}}]},
    max_total_charge_usd=Decimal("0.05"),
)
for row in client.dataset(run.default_dataset_id).iterate_items():
    print(row["index"], row["status"], row["url"])
```

- [`examples/bulk_http.py`](examples/bulk_http.py) — several API calls in one run; an API key goes in `secretHeaders` (encrypted, masked in the output), not in the request list.
- [`examples/merge_dedup.py`](examples/merge_dedup.py) — `python examples/merge_dedup.py DATASET_ID_1 DATASET_ID_2`: merge the results of several runs, dedupe by `url`, print the per-dataset summary.
- [`examples/url_status.py`](examples/url_status.py) — `python examples/url_status.py urls.txt`: status code, final URL and result (`ok` / `broken` / `error` / `unverified` / `robots_disallowed` / `skipped`) for each line of a file.

These use apify-client 3.x (`run.default_dataset_id`). With apify-client 1.x/2.x the run is a dict: `run["defaultDatasetId"]`.

## cURL

One call that runs the actor and returns its rows. It waits up to 300 seconds; a longer run answers `408` — start those with `POST /v2/actors/<actor>/runs` and read the dataset later.

```bash
curl -sS -X POST "https://api.apify.com/v2/actors/dojito~bulk-http-request-runner/run-sync-get-dataset-items?maxTotalChargeUsd=0.05" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"requests": [{"url": "https://httpbin.org/get"}]}'
```

All three actors: [`examples/curl.sh`](examples/curl.sh). Add `format=csv` to the query string for CSV.

## n8n (HTTP Request node)

Import [`examples/n8n-bulk-http.json`](examples/n8n-bulk-http.json) (Workflows → Import from file), then open the HTTP node and pick or create the Header Auth credential (the file has none). Or set an HTTP Request node by hand:

| Setting | Value |
|---|---|
| Method | `POST` |
| URL | `https://api.apify.com/v2/actors/dojito~bulk-http-request-runner/run-sync-get-dataset-items?maxTotalChargeUsd=0.05` |
| Authentication | Generic Credential Type → **Header Auth**: name `Authorization`, value `Bearer <your token>` (stored in n8n credentials, not in the workflow) |
| Send Body | on · Body Content Type **JSON** · Specify Body **Using JSON**: `{"requests": [{"url": "https://httpbin.org/get"}]}` |
| Options → Timeout | `300000` (ms) — the default 10 s is shorter than most runs |

n8n turns the returned array into one item per row. Swap the URL's actor name (`merge-dedup-datasets`, `url-status-broken-link-checker`) and the JSON body to call the other two. Bulk HTTP Request Runner can also POST each row to an n8n **Webhook** node as it finishes — set its `callbackUrl` input.

## Use them responsibly

Call only APIs and URLs you are allowed to use, with your own keys, and respect each site's terms and rate limits. Bulk HTTP Request Runner is an API caller, not a scraper: no proxies, no browser, no CAPTCHA solving.

## More actors

All my public actors: https://apify.com/dojito · Questions or bugs: djkim@dojito.com or the Issues tab of each actor page.

## License

[MIT](LICENSE). The examples are provided as is. Apify and n8n are trademarks of their owners; this repository is not affiliated with or endorsed by them.
