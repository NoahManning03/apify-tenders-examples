# Which public tender feed should you use? TED, Find a Tender, Contracts Finder, AusTender and the World Bank compared

A practical comparison of five official, free procurement feeds, written for people who want tender and award data in a script, a spreadsheet or an n8n workflow. It covers what each feed publishes, how you query it, and the quirks that cause empty or confusing results.

The example code in this repo calls these feeds through the Scraper Shop Actors on Apify (disclosure: we make them). Everything below about the official feeds applies whether or not you use them.

## The short version

| You need | Start with | Why |
| --- | --- | --- |
| EU tenders and awards, all member states | TED Search API | One API for every EU notice, expert-query filters, no key |
| UK tenders above the legal threshold | Find a Tender | The UK's above-threshold service since 2021, OCDS releases |
| Smaller UK public contracts and awards | Contracts Finder | Below-threshold UK notices that never reach Find a Tender |
| Australian Government contract awards | AusTender OCDS API | Publishes contract notices (awards), queried by date range |
| Development-project procurement worldwide | World Bank procurement notices | Notices for World Bank financed projects, many countries |

If you sell to UK public bodies, check both Find a Tender and Contracts Finder. They split by contract value, so using only one misses part of the market.

## Feed by feed

### TED (EU)

- Endpoint: `POST https://api.ted.europa.eu/v3/notices/search`
- Query style: TED expert query, for example `publication-date>=20261201 AND buyer-country=DEU SORT BY publication-date DESC`.
- Shape: TED's own JSON. Text fields such as titles are maps keyed by language, and lot fields are parallel arrays.
- Quirk: TED publishes Monday to Friday. A check on Saturday or Sunday for "the last day" usually returns nothing, which is normal, not a broken feed.
- Docs: https://docs.ted.europa.eu/api/latest/search.html

### Find a Tender (UK, above threshold)

- Endpoint: `GET https://www.find-tender.service.gov.uk/api/1.0/ocdsReleasePackages`
- Query style: date windows (`updatedFrom`, `updatedTo`) plus a cursor in `links.next`.
- Shape: OCDS release packages.
- Quirk: the window is on update time, so an amended notice reappears with a new release. Keep the notice id and compare, rather than treating every release as new.

### Contracts Finder (UK, below threshold)

- Endpoint: `GET https://www.contractsfinder.service.gov.uk/Published/Notices/OCDS/Search`
- Query style: date windows plus a cursor.
- Shape: OCDS release packages.
- Quirk: some notices also appear on Find a Tender. If you merge UK sources, dedupe on buyer, title and deadline, not only on the id, because the ids differ between the two services.

### AusTender (Australia, contract awards)

- Endpoint: `GET https://api.tenders.gov.au/ocds/findByDates/contractPublished/{from}/{to}`
- Query style: a published-date range in the path.
- Shape: OCDS, with amounts as strings.
- Quirk: when a date range contains no records, AusTender answers **HTTP 400** with `"No Records found for Date Range"`. That is an empty result, not an outage. Treat that specific 400 as zero rows. We checked this on 26 December 2026 for a range covering the Christmas weekend.
- Quirk: the feed is awards, so it tells you who won and for how much. It is not a list of open opportunities.

### World Bank procurement notices

- Endpoint: `GET https://search.worldbank.org/api/v2/procnotices?format=json`
- Query style: `qterm` for text, `os` for offset, `rows` for page size, `srt=noticedate desc`.
- Shape: JSON, with HTML inside `notice_text`.
- Quirk: notices can arrive in batches. On 26 December 2026 the newest notice date in the feed was 16 December 2026, so a "last 3 days" query returned nothing even though the feed was working. Use a wider window, such as 30 days, before deciding the source is down.

## Normalising across feeds

If you combine feeds, these are the fields worth mapping to one schema:

- `source` and `source_id`: keep both, because ids are only unique within a source.
- `title`: TED titles often start with the country and category, for example "Germany – IT services – …". Keep the original too.
- `buyer_name` and `buyer_country`: use ISO 3166 alpha-3 country codes so filters match across feeds.
- `notice_type`: map each feed's own labels to `tender` or `award`.
- `published_at` and `deadline`: convert to ISO dates. TED deadlines are per lot, so keep the earliest and the list.
- `value_amount` and `value_currency`: AusTender sends amounts as strings; parse them.
- `notice_url`: keep it. Amendments and deadline changes are posted on the notice page.
- `licence` and `attribution`: each source has its own licence (see below).

Drop contact-person details when you store rows. The feeds include contact names, emails and phone numbers that you do not need for tender discovery.

## Alerts: "only new since last run"

A daily alert job needs memory:

1. Store the ids you have already seen, per source.
2. On each run, fetch the window since the last run, with some overlap for late updates.
3. Report ids you have not seen, and notices whose content changed.
4. Only mark a source as initialised after a complete read of it. If a source failed or returned an error that you mistook for failure, do not treat its next successful read as all new, and do not silently swallow it either. Decide explicitly and log it.

## Licences and attribution

- TED: Commission Decision 2011/833/EU. © European Union, source: TED.
- Find a Tender and Contracts Finder: Open Government Licence v3.0.
- AusTender: CC BY 3.0 AU.
- World Bank: CC BY 4.0.

Not affiliated with or endorsed by the EU, UK Government, Australian Government or World Bank.

## Code

- Python: [`python/`](python/)
- JavaScript: [`javascript/`](javascript/)
- n8n workflow, daily EU/UK tenders to Google Sheets and email: [`n8n/`](n8n/)
