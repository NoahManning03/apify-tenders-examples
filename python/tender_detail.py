"""Fetch full notice records (description, lots, documents, award details) with the
Tender Notice Detail Actor. Accepts `source:id` or a public notice URL.

Requires: pip install apify-client   (uses apify-client 3.x API)
"""
import os
from decimal import Decimal

from apify_client import ApifyClient

client = ApifyClient(os.environ["APIFY_TOKEN"])

run = client.actor("scrapershop~tender-notice-detail").call(
    run_input={
        "notices": [
            "ted:846757-2026",
            "https://www.contractsfinder.service.gov.uk/Notice/45818e11-5878-4010-9b62-f4b73f77e74b",
            "find_a_tender:116322-2026",
            "austender:CN4293850",
            "world_bank:OP00420406",
        ]
    },
    max_total_charge_usd=Decimal("0.10"),  # optional spend cap for the run
)

for n in client.dataset(run.default_dataset_id).iterate_items():
    print(f"\n{n['source']}:{n['source_id']}  {n['title'][:90]}")
    print(f"  buyer: {n.get('buyer_name')}  deadline: {n.get('deadline')}")
    print(f"  lots: {len(n.get('lots') or [])}  documents: {len(n.get('document_urls') or [])}")
    print(f"  description: {(n.get('description') or '')[:200]}")
