# Public Tenders API Examples: TED API, Find a Tender API, Contracts Finder, AusTender and World Bank in one schema

Code examples for getting **public tenders and contract awards** from five official open procurement feeds through one API, using the [Apify](https://apify.com) Actors:

| Actor | What it does | Price |
| --- | --- | --- |
| [Global Public Tenders Search](https://apify.com/scrapershop/public-tenders-search) | Search all five feeds with one query and get one normalised table | $3 / 1,000 results |
| [Tender Notice Detail](https://apify.com/scrapershop/tender-notice-detail) | Full record for a notice: description, lots, documents, award details, amendments | $5 / 1,000 results |
| [Public Tender Alerts & Awards Monitor](https://apify.com/scrapershop/tender-alerts-monitor) | Scheduled watch: returns only notices that are new, amended or newly awarded since the last run | $4 / 1,000 alerts |

All three read the **official JSON APIs** of the source portals. No HTML scraping, no logins, no proxies.

## Which Actor do I need?

| If you want to... | Use | Link |
| --- | --- | --- |
| Pull a list of matching tenders now (by keyword, country, CPV, value or date) | Global Public Tenders Search | https://apify.com/scrapershop/public-tenders-search |
| Get the full record for notices you already found (description, lots, documents, award details) | Tender Notice Detail | https://apify.com/scrapershop/tender-notice-detail |
| Get alerted only when something is new, amended or newly awarded | Public Tender Alerts & Awards Monitor | https://apify.com/scrapershop/tender-alerts-monitor |

A common setup: run **Search** once to size the market, schedule **Monitor** daily for new notices, and call **Detail** only for the notices worth reading. All three return the same core fields, so one parser handles every output.

Choosing a feed? See [which public tender feed to use](GUIDE-public-tender-feeds.md): TED, Find a Tender, Contracts Finder, AusTender and the World Bank compared.

## Why not call each official API directly?

You can, and for a single portal that is often the right choice. The official APIs are free. The work starts when you need more than one:

| | TED Search API (EU) | Find a Tender API (UK) | Contracts Finder OCDS (UK) | AusTender OCDS (AU) | World Bank procurement notices |
| --- | --- | --- | --- | --- | --- |
| Endpoint | `POST https://api.ted.europa.eu/v3/notices/search` | `GET https://www.find-tender.service.gov.uk/api/1.0/ocdsReleasePackages` | `GET https://www.contractsfinder.service.gov.uk/Published/Notices/OCDS/Search` | `GET https://api.tenders.gov.au/ocds/findByDates/contractPublished/{from}/{to}` | `GET https://search.worldbank.org/api/v2/procnotices` |
| Format | TED JSON, text fields as per-language maps (e.g. `{"deu": [...]}`), parallel arrays per lot | OCDS release packages | OCDS release packages | OCDS, amounts as strings | JSON with HTML inside `notice_text` |
| Query style | TED expert-query syntax | Date windows + cursor (`links.next`) | Date windows + cursor | Date windows + cursor | `qterm`, offset `os` |
| Contact-person data in feed | Yes (dropped by our Actors) | Yes (dropped) | Yes (dropped) | Yes (dropped) | Yes (dropped) |
| Licence | Commission Decision 2011/833/EU | OGL v3.0 | OGL v3.0 | CC BY 3.0 AU | CC BY 4.0 |

Our Actors normalise all five into one row format, apply the same filters (keyword, country, CPV, notice type, date window, value) across them, drop contact-person data at parse time, and keep per-source state for "only new since last run" alerts.

## Quick start

1. Create a free Apify account and copy your API token (Console, Settings, API & Integrations).
2. `export APIFY_TOKEN=...`

The simplest call is one HTTP POST to the run-sync endpoint, which runs the Actor and returns the dataset items in the same response:

```bash
curl -X POST "https://api.apify.com/v2/acts/scrapershop~public-tenders-search/run-sync-get-dataset-items?format=json&clean=1" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"sources":["ted"],"countries":["DEU"],"cpvCodes":["72000000"],"publishedSince":"14d","maxItems":100}'
```

The sync endpoint waits up to 300 seconds. Our test runs finished in 2 to 5 seconds.

## Examples

| File | Language | Shows |
| --- | --- | --- |
| [`python/search_tenders.py`](python/search_tenders.py) | Python, standard library | Keyword search across TED and the two UK services |
| [`python/tender_detail.py`](python/tender_detail.py) | Python, `apify-client` 3.x | Full records for five notices, one per source, with a spend cap |
| [`python/daily_tender_alerts.py`](python/daily_tender_alerts.py) | Python, standard library | Daily "only new" alerts written to CSV (cron-ready) |
| [`javascript/search_tenders.mjs`](javascript/search_tenders.mjs) | Node.js 18+, built-in `fetch` | UK awards over £1m, sorted by value |
| [`javascript/tender_detail_and_monitor.mjs`](javascript/tender_detail_and_monitor.mjs) | Node.js, `apify-client` 3.x | One detail lookup plus a keyword monitor |

## n8n workflow

[`n8n/`](n8n/) has a workflow that runs the monitor every morning at 07:00, appends new or changed EU/UK tenders to a Google Sheet and sends one digest email. There are two versions: one uses the HTTP Request node, the other the Apify community node. Setup is in [`n8n/README.md`](n8n/README.md).

## Input reference

**Search** (`public-tenders-search`): `query`, `sources[]` (`ted`, `contracts_finder`, `find_a_tender`, `austender`, `world_bank`), `countries[]` (ISO-3), `cpvCodes[]`, `noticeTypes[]` (`tender`, `award`), `publishedSince` (date or `3d`), `deadlineAfter`, `minValue`, `maxValue`, `currency`, `maxItems` (default 25, max 5,000), `sortBy` (`published`, `deadline`, `value`). Empty input `{}` returns the last 3 days from all five feeds.

**Detail** (`tender-notice-detail`): `notices[]` of `source:id` or public notice URL, `includeLots`, `includeDocuments`, `language`.

**Monitor** (`tender-alerts-monitor`): `watchlists[]` (`name`, `keywords[]`, `cpvPrefixes[]`, `countries[]`, `minValue`), `mode` (`newTenders`, `awards`, `both`), `sources[]`, `publishedSince`, `maxItems`, `stateKey` (one per watch), `webhookUrl`.

## Output schema (all three Actors)

`source`, `source_id`, `notice_url`, `title`, `buyer_name`, `buyer_country`, `notice_type`, `status`, `published_at`, `deadline`, `cpv_codes[]`, `unspsc_codes[]`, `procedure_type`, `value_amount`, `value_currency`, `awarded_to[]`, `language`, `licence`, `attribution`, `scraped_at`.
Detail adds `description`, `lots[]`, `document_urls[]`, `award_details`, `amendments`. Monitor adds `watchlist`, `change_type` (`new`, `amended`, `awarded`), `matched_terms[]`, `possible_duplicate_of`.

## FAQ

**Is there a TED API?** Yes. The EU publishes an official TED Search API (`https://api.ted.europa.eu/v3/notices/search`) that anyone can call without a key. These Actors call it for you and return TED notices in the same schema as the UK, Australian and World Bank feeds.

**Is there a Find a Tender API?** Yes. Find a Tender publishes OCDS release packages at `https://www.find-tender.service.gov.uk/api/1.0/ocdsReleasePackages`. These Actors read that feed and Contracts Finder's OCDS feed together as "UK".

**Is AusTender included?** Yes, AusTender contract notices (awards) through its official OCDS API.

**Do I need an API key for the source portals?** No. All five official feeds are anonymous. You only need your Apify token to run the Actors.

**Is personal data included?** No. Contact names, emails, phone numbers and OCDS `contactPoint` blocks are dropped before output. Supplier names on awards are organisation names as published.

## Tested

All five snippets were run on 8 December 2026 with the owning account's token, before the Actors went public, and each returned data (search: 50 rows; detail: 5 notices, one per source; monitor: first-run seeding, 14 alerts for the "IT services" watchlist).

## Public procurement data resources

Official sources and open projects worth knowing, whether or not you use our Actors:

**Official feeds and docs**
- [TED Search API docs](https://docs.ted.europa.eu/api/latest/search.html) - EU notices, expert-query syntax
- [Find a Tender](https://www.find-tender.service.gov.uk/) - UK above-threshold notices, OCDS API
- [Contracts Finder](https://www.contractsfinder.service.gov.uk/) - UK notices and awards, OCDS API
- [AusTender](https://www.tenders.gov.au/) - Australian Government contract notices
- [World Bank procurement notices](https://projects.worldbank.org/en/projects-operations/procurement) - procurement under World Bank financed projects
- [Open Contracting Data Standard](https://standard.open-contracting.org/) - the schema behind the UK and Australian OCDS feeds
- [Open Contracting Partnership: data registry](https://data.open-contracting.org/) - OCDS datasets from many countries

**Open-source lists**
- [awesome-public-datasets: Government](https://github.com/awesomedata/awesome-public-datasets#government) - includes public procurement datasets
- [makegov/awesome-procurement-data](https://github.com/makegov/awesome-procurement-data) - US federal procurement data resources

## License

The example code in this repository is MIT licensed. See [`LICENSE`](LICENSE). The tender data itself stays under each source's licence listed below.

## Attribution

- TED: Commission Decision 2011/833/EU. © European Union, source: TED.
- Contracts Finder and Find a Tender: Contains public sector information licensed under the Open Government Licence v3.0.
- AusTender: CC BY 3.0 AU. AusTender materials are released by the Department of Finance. AusTender materials are subject to change and should be verified on the AusTender website to ensure the information is up to date and correct: www.tenders.gov.au.
- World Bank: CC BY 4.0. The World Bank: Procurement Notices: World Bank Search API.

Uses official open data; not affiliated with or endorsed by the EU, UK Government, Australian Government or World Bank.
