"""Daily alerts: run the Public Tender Alerts & Awards Monitor Actor and print only
notices that are new, amended or newly awarded since the previous run.

Schedule this with cron, e.g. every day at 07:00:
  0 7 * * * APIFY_TOKEN=... python3 daily_tender_alerts.py >> alerts.log
"""
import csv
import json
import os
import urllib.request

ACTOR = "scrapershop~tender-alerts-monitor"
URL = f"https://api.apify.com/v2/acts/{ACTOR}/run-sync-get-dataset-items?format=json&clean=1"

actor_input = {
    "mode": "both",
    "sources": ["ted", "contracts_finder", "find_a_tender"],
    "publishedSince": "1d",
    "maxItems": 500,
    "stateKey": "python-eu-uk-daily",  # one key per watch
    "watchlists": [
        {"name": "IT services", "keywords": ["software", "cloud"], "cpvPrefixes": ["72"]}
    ],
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
    alerts = json.load(resp)

fields = ["change_type", "source", "source_id", "published_at", "deadline", "buyer_name",
          "buyer_country", "title", "value_amount", "value_currency", "awarded_to", "notice_url"]
with open("new_tenders.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
    w.writeheader()
    for a in alerts:
        row = dict(a)
        row["awarded_to"] = "; ".join(a.get("awarded_to") or [])
        w.writerow(row)

print(f"{len(alerts)} new/changed alerts written to new_tenders.csv")
