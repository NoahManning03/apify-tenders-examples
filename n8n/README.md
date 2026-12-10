# n8n template: daily new EU/UK public tenders to Google Sheet + email

Every morning at 07:00, n8n runs the **Public Tender Alerts & Awards Monitor** Actor on Apify. The Actor remembers what it has already seen, so each run returns only tenders that are **new or changed** since the day before. n8n appends those alerts to a Google Sheet and sends one digest email. If nothing new matched, nothing is written and no email goes out.

Sources in this template: **EU TED**, **UK Contracts Finder** and **UK Find a Tender**. The Actor can also watch AusTender and the World Bank; add them to `sources` if you want them.

## Files

| File | Use it when |
| --- | --- |
| `daily-eu-uk-tenders-to-google-sheet-and-email.json` | **Default.** Uses n8n's built-in HTTP Request node to call the Apify API. No extra packages needed. |
| `daily-eu-uk-tenders-to-google-sheet-and-email.apify-node.json` | You already have the Apify community node (`@apify/n8n-nodes-apify`, n8n 1.57+) installed. Same flow, different run node. |

Flow: `Every day at 07:00`, then `Run tender monitor`, then `Keep alerts, flatten for Sheets`. From there it splits into two branches: `Append to Google Sheet`, and `Build email digest` followed by `Send Gmail digest`.

## Import

1. In n8n, open a new workflow, then **⋯, then Import from file** and pick one of the JSON files.
2. Attach credentials (below), set your spreadsheet and recipient, then run once by hand before activating.

## Credentials

| Node | Credential | How to set it |
| --- | --- | --- |
| Run tender monitor (Apify API) | Header Auth | Name: `Authorization`. Value: `Bearer <your Apify API token>`. Get the token in Apify Console, Settings, API & Integrations. |
| Run tender monitor (Apify node) | Apify API | Paste your Apify API token. |
| Append to Google Sheet | Google Sheets OAuth2 | Connect the Google account that owns the sheet. |
| Send Gmail digest | Gmail OAuth2 | Connect the Gmail account that sends the digest. Swap this node for Outlook, SMTP or Slack if you prefer. |

## Google Sheet

Create a spreadsheet with a tab named `Tenders` and this header row (the node maps fields to columns by name):

```
source, source_id, change_type, watchlist, matched_terms, title, buyer_name, buyer_country, notice_type, published_at, deadline, value_amount, value_currency, cpv_codes, awarded_to, possible_duplicate_of, notice_url, licence, attribution
```

Put the spreadsheet ID (the long part of the sheet URL) into *Append to Google Sheet*.

## The Actor input used

```json
{
  "mode": "newTenders",
  "sources": ["ted", "contracts_finder", "find_a_tender"],
  "publishedSince": "1d",
  "maxItems": 500,
  "stateKey": "n8n-eu-uk-daily",
  "watchlists": [
    { "name": "My keywords", "keywords": ["software", "cloud", "cyber security"], "cpvPrefixes": [], "countries": [] }
  ]
}
```

- `watchlists[].keywords`: case-insensitive substring match on title and description. A notice matches if **any** keyword matches.
- `cpvPrefixes`: e.g. `["72"]` for IT services, `["45"]` for construction. Combined with keywords using AND.
- `countries`: ISO-3 codes, e.g. `["DEU", "GBR"]`.
- `minValue`: drop notices below a published value.
- `mode`: `newTenders`, `awards`, or `both`.
- `stateKey`: the Actor's memory of seen notices. Use a different key for each separate watch, so two workflows do not share memory.
- `maxItems`: how many notices the run **reads** from the feeds (split across sources) before watchlist filters apply. Keep it high (500) for narrow keywords, otherwise a keyword match further down the feed can be missed.

HTTP Request node call:

```
POST https://api.apify.com/v2/acts/scrapershop~tender-alerts-monitor/run-sync-get-dataset-items?format=json&clean=1&timeout=280
Authorization: Bearer <token>
Content-Type: application/json
```

The sync endpoint waits up to 300 seconds. Monitor runs in our tests took about 3 to 5 seconds.

## What the first run does

The first run has no memory, so it seeds the Actor's state and returns the latest matches (up to `maxItems`). Later runs return only new or changed notices. Expect a longer first digest.

## Cost

- Apify pay-per-event: **$0.004 per alert** returned by the monitor. A day with 20 new matches costs $0.08. A day with nothing new costs $0 for results. Apify also charges a $0.00005 start event per run.
- To cap spend per run, add `&maxTotalChargeUsd=1` to the HTTP Request URL, or set **Maximum Cost per Run (USD)** in the Apify node.
- n8n Cloud and Google/Gmail usage follow your own plans.

## Tested

- Both JSON files parse and the node graph is wired as above.
- The two Code nodes were run in Node.js 24 against real monitor output from 8 December 2026: 7 tender rows flattened into sheet columns, and one HTML digest built with linked titles. Empty results and error objects produce 0 rows, so no sheet write and no email.
- The Apify node parameters were checked against `@apify/n8n-nodes-apify` 0.10.0 source (resource `Actors`, operation `Run actor and get dataset`, `actorId` as a string, `customBody` for input JSON).
- **Not yet imported into a live n8n instance.** The Actor is public on the Store since 9 December 2026, so any Apify account can run it with its own token.

## Attribution

TED: © European Union, source: TED (Commission Decision 2011/833/EU). Contracts Finder and Find a Tender: Contains public sector information licensed under the Open Government Licence v3.0. Uses official open data; not affiliated with or endorsed by the EU or UK Government.
