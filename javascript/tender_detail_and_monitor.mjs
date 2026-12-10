// Tender Notice Detail + daily monitor with the official Apify JS client.
//   npm install apify-client
//   APIFY_TOKEN=... node tender_detail_and_monitor.mjs

import { ApifyClient } from 'apify-client';

const client = new ApifyClient({ token: process.env.APIFY_TOKEN });

// 1) Full record for one TED notice
const detailRun = await client.actor('scrapershop~tender-notice-detail').call({
  notices: ['ted:846757-2026'],
  includeLots: true,
  includeDocuments: true,
});
const { items: details } = await client.dataset(detailRun.defaultDatasetId).listItems();
for (const n of details) {
  console.log(`${n.source}:${n.source_id} — ${n.title}`);
  console.log(`  lots: ${(n.lots ?? []).length}, documents: ${(n.document_urls ?? []).length}`);
}

// 2) Only what is new or changed since the last run of this watch (stateKey)
const monitorRun = await client.actor('scrapershop~tender-alerts-monitor').call(
  {
    mode: 'newTenders',
    sources: ['ted', 'contracts_finder', 'find_a_tender'],
    publishedSince: '1d',
    maxItems: 500,
    stateKey: 'js-eu-uk-daily',
    watchlists: [{ name: 'Cyber', keywords: ['cyber security', 'cybersecurity'] }],
  },
  { maxTotalChargeUsd: 1 }, // optional spend cap for the run
);
const { items: alerts } = await client.dataset(monitorRun.defaultDatasetId).listItems();
for (const a of alerts) {
  console.log(`[${a.change_type}] [${a.source}] ${a.title.slice(0, 80)} — ${a.notice_url}`);
}
console.log(`${alerts.length} new/changed alerts`);
