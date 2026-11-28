# AI Risk Sentiment Index 2016-2026: Methodology

## Construct
The index measures how much concern a person publicly expressed, in a given year, that AI endangers humanity. It is NOT p(doom), NOT general AI optimism/enthusiasm, and NOT a measure of whether they work on safety.

## Scale (editorial, 0-100)
0 dismisses serious threats to humanity | 25 low concern, risks manageable | 50 moderate, significant risks require mitigation | 75 high, catastrophic outcomes credible | 100 extreme, existential threat needs urgent intervention. Intermediate values (steps of 5) allowed. Scores are editorial judgments, not probabilities or measurements.

## Unit of observation
One representative record per person per calendar year: the dated statement that best reflects that person's position that year. A single statement is a sample, not a full account of a person's year; where same-year statements pull in different directions, the contradiction is recorded in `contradictory_statements`.

## Evidence rules
- Each scored cell cites a quotation, publication date, source title and URL.
- Primary sources (own interview, talk, paper, post, testimony, podcast, tweet) preferred; secondary sources only where they directly quote the person (flagged `source_type`).
- Nothing is back-filled or extrapolated: if no dated, explicit statement was found for that year, the cell is `missing`, with a reason in `notes`.
- `verification`: `page_checked` = the source page was opened and the quote confirmed; `snippet_only` = quote and date come from search-result text only and should be treated as less certain.
- `confidence`: high (explicit, dated, primary, on-topic), medium, low.

## Change vs. emphasis
When scores move, the justification states whether the person's underlying view changed or only emphasis, time horizon, or risk type (e.g. near-term misuse vs. extinction risk) shifted. Do not read year-to-year movement as opinion change without checking that field.

## Search protocol (reproducibility)
Every person-year received at least one year-specific web search (year in the query). All queries are logged in `data/search_log.csv`. Additional searches were run when the first was thin. Raw researcher output: `data/raw/<slug>.json`. Pipeline: `scripts/build.py` validates and regenerates every output deterministically from raw files.

## Validation applied by build.py
A cell marked found must have quote, URL and score, else it is downgraded to missing; publication dates outside the target year are flagged; absent years are marked missing.

## Limitations
Web search is US-only and snippet-based, so coverage skews toward English, widely indexed sources. Social-media posts and podcast speech are hard to date or verify via search. Single researcher-pass scoring has no inter-rater check: scores are the editorial judgment of one pass and should be independently re-scored or spot-checked before being cited. Earlier preliminary scores were not used.

## Extending to 100 people
1. Append `{slug, name, cohort}` to `data/people.json`. 2. Produce `data/raw/<slug>.json` per `docs/RESEARCH_PROTOCOL.md`. 3. Run `python3 scripts/build.py`. The dashboard, CSV, Excel and coverage stats adapt automatically (colour palette cycles; use the cohort filter).
