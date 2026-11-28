# Research protocol (given to every researcher)

Goal: for ONE person, produce one record per year 2016..2026 (11 records) in
`ai-risk-index/data/raw/<slug>.json`, reflecting their publicly expressed concern
about AI's dangers to humanity that year.

## Search rules
- Run at least ONE separate WebSearch per year, with the year in the query
  (e.g. `"Geoffrey Hinton" AI risk 2019 interview`). Log every query in `searches`.
- If the first result is thin, run more queries for that year; log them all.
- Prefer primary sources: the person's own interview transcripts, talks, papers,
  blog posts, podcasts, tweets/X posts, testimony. Secondary press is acceptable
  only if it directly quotes the person; mark that in `source_type`.
- Only quote text you actually saw in search results. NEVER invent quotes, dates
  or URLs. NEVER back-fill a year from later/earlier opinions.
- If you cannot find dated, explicit evidence from that year, set
  `evidence_status: "missing"`, score/quote/url null, and explain in `notes`.
- Publication date must be the date of the statement/publication (ISO, or
  YYYY-MM / YYYY if only that is known; say so in `date_precision`).
- If a WebSearch snippet is all you have, say `verification: "snippet_only"`;
  if you opened/confirmed the page, `verification: "page_checked"` (use WebFetch
  if available).

## Scoring (editorial, 0-100; NOT p(doom), NOT optimism)
0 explicitly dismisses serious threats to humanity; 25 low concern, risks
manageable; 50 moderate, significant risks need mitigation; 75 high, catastrophic
outcomes credible; 100 extreme, existential threat needs urgent intervention.
Intermediate values allowed (use multiples of 5). Distinguish real change of
opinion from change of emphasis/time horizon/risk type; mention in `justification`.
Confidence: high (explicit, dated, primary, on-topic) / medium / low.
Put any same-year statement pulling the other way in `contradictions` (else null).

## Output JSON (exact shape)
{
 "name": "...", "slug": "...",
 "searches": [{"year": 2016, "query": "...", "n_results_useful": 0}],
 "records": [{
   "year": 2016, "evidence_status": "found|missing",
   "score": 40 | null, "quote": "..." | null, "publication_date": "2016-05-01" | null,
   "date_precision": "day|month|year", "source_title": "..." | null,
   "source_url": "https://..." | null, "source_type": "primary|secondary_quoting",
   "verification": "page_checked|snippet_only", "justification": "...",
   "confidence": "high|medium|low", "contradictions": "..." | null, "notes": "..."
 }]   // exactly 11 records, years 2016..2026
}
Keep quotes short (<=40 words). Write the file with valid JSON, then validate it
with `python3 -c "import json;json.load(open(PATH))"`.
