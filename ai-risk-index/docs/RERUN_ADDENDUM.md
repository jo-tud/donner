# Re-run addendum (read after RESEARCH_PROTOCOL.md)
You are filling GAPS in an existing file data/raw/<slug>.json. Rules:
- Only work on the years listed in your task. Do NOT change records with evidence_status "found".
- For each target year, run a fresh year-specific WebSearch (year in query). Add one entry per query to "searches" with
  "status": "ok" (search returned) or "failed" (error/limit/budget; then do NOT mark the year searched), plus "n_results_useful".
- Do the searches ONE AT A TIME (never in parallel). If you get "too many requests", stop that call, continue with the next year after a different step; if you get a usage/budget limit, STOP searching immediately, leave remaining years untouched, and report which years remain unsearched. Never try to work around limits.
- Replace a year's "missing" record only if you found a dated, explicit statement from that year (same schema as before). Otherwise keep it missing and update "notes" to say the search ran and found nothing usable (or that it was not run).
- Edit the file in place (read it, modify the records/searches, write valid JSON, validate with python json.load).
- Reply in <=3 lines: searches that ran OK, years newly found, years still unsearched.
