"""Search EU, UK, Australian and World Bank public tenders with one call to the
Global Public Tenders Search Actor on Apify. Uses only the Python standard library.

Set APIFY_TOKEN in your environment (Apify Console > Settings > API & Integrations).
"""
import json
import os
import urllib.request

ACTOR = "scrapershop~public-tenders-search"
URL = f"https://api.apify.com/v2/acts/{ACTOR}/run-sync-get-dataset-items?format=json&clean=1"

actor_input = {
    "query": "software",
    "sources": ["ted", "contracts_finder", "find_a_tender"],
    "publishedSince": "7d",
    "maxItems": 50,
}

req = urllib.request.Request(
    URL,
    data=json.dumps(actor_input).encode(),
    method="POST",
    headers={
        "Authorization": f"Bearer {os.environ['APIFY_TOKEN']}",
        "Content-Type": "application/json",
    },
)
with urllib.request.urlopen(req, timeout=310) as resp:
    items = json.load(resp)

for t in items:
    value = f"{t['value_amount']:,.0f} {t['value_currency']}" if t.get("value_amount") else ""
    print(f"[{t['source']}] {t['published_at']} | {t['buyer_country']} | {t['title'][:80]} | {value}")
print(f"{len(items)} notices")
