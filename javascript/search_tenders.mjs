// Search EU, UK, Australian and World Bank public tenders with one call to the
// Global Public Tenders Search Actor on Apify. Node.js 18+ (built-in fetch).
//   APIFY_TOKEN=... node search_tenders.mjs

const ACTOR = 'scrapershop~public-tenders-search';
const url = `https://api.apify.com/v2/acts/${ACTOR}/run-sync-get-dataset-items?format=json&clean=1`;

const input = {
  sources: ['contracts_finder', 'find_a_tender'],
  countries: ['GBR'],
  noticeTypes: ['award'],
  minValue: 1000000,
  currency: 'GBP',
  publishedSince: '30d',
  sortBy: 'value',
  maxItems: 50,
};

const res = await fetch(url, {
  method: 'POST',
  headers: {
    Authorization: `Bearer ${process.env.APIFY_TOKEN}`,
    'Content-Type': 'application/json',
  },
  body: JSON.stringify(input),
});
if (!res.ok) throw new Error(`Apify API ${res.status}: ${await res.text()}`);
const items = await res.json();

for (const t of items) {
  const value = t.value_amount ? `${Number(t.value_amount).toLocaleString('en-GB')} ${t.value_currency ?? ''}` : '';
  console.log(`[${t.source}] ${t.published_at} | ${t.buyer_name} | ${t.title.slice(0, 80)} | ${value} | ${(t.awarded_to ?? []).join(', ')}`);
}
console.log(`${items.length} notices`);
