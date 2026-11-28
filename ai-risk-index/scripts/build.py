#!/usr/bin/env python3
"""Merge data/raw/*.json -> dataset.json, CSV, XLSX, dashboard.html, COVERAGE.md.
Add people: append to data/people.json, drop data/raw/<slug>.json, re-run."""
import json, csv, os, sys, re
from datetime import date
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda *p: os.path.join(ROOT, *p)
YEARS = list(range(2016, 2027))
people = json.load(open(D('data/people.json')))
COLS = ['name','year','evidence_status','concern_score','quotation','publication_date','date_precision',
        'source_title','source_url','source_type','verification','scoring_justification','confidence','contradictory_statements','notes']
rows, searches, problems, missing_files = [], [], [], []
for p in people:
    f = D('data/raw', p['slug'] + '.json')
    if not os.path.exists(f):
        missing_files.append(p['name']); continue
    try: d = json.load(open(f))
    except Exception as e:
        problems.append(f"{p['slug']}: invalid JSON {e}"); continue
    by = {r['year']: r for r in d.get('records', [])}
    for s in d.get('searches', []): searches.append({'name': p['name'], **s})
    for y in YEARS:
        r = by.get(y)
        if r is None:
            problems.append(f"{p['slug']} {y}: record absent -> marked missing")
            r = {'evidence_status': 'missing', 'notes': 'No record returned by researcher.'}
        found = r.get('evidence_status') == 'found'
        if found and not (r.get('source_url') and r.get('quote') and r.get('score') is not None):
            problems.append(f"{p['slug']} {y}: 'found' without url/quote/score -> downgraded to missing")
            found = False; r['notes'] = (r.get('notes') or '') + ' [auto-downgraded: incomplete evidence]'
        if found and not str(r.get('publication_date') or '').startswith(str(y)):
            problems.append(f"{p['slug']} {y}: publication_date {r.get('publication_date')} outside year (check)")
        rows.append({'name': p['name'], 'slug': p['slug'], 'year': y,
            'evidence_status': 'found' if found else 'missing',
            'concern_score': r.get('score') if found else None,
            'quotation': r.get('quote') if found else None,
            'publication_date': r.get('publication_date') if found else None,
            'date_precision': r.get('date_precision') if found else None,
            'source_title': r.get('source_title') if found else None,
            'source_url': r.get('source_url') if found else None,
            'source_type': r.get('source_type') if found else None,
            'verification': r.get('verification') if found else None,
            'scoring_justification': r.get('justification') if found else None,
            'confidence': r.get('confidence') if found else None,
            'contradictory_statements': r.get('contradictions') if found else None,
            'notes': r.get('notes')})
out = {'generated': str(date.today()), 'years': YEARS, 'people': [p for p in people if p['name'] not in missing_files], 'rows': rows}
json.dump(out, open(D('data/dataset.json'), 'w'), indent=1, ensure_ascii=False)
with open(D('data/ai_risk_sentiment.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.DictWriter(fh, fieldnames=COLS, extrasaction='ignore'); w.writeheader(); w.writerows(rows)
with open(D('data/search_log.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.DictWriter(fh, fieldnames=['name','year','query','n_results_useful'], extrasaction='ignore'); w.writeheader(); w.writerows(searches)

# coverage
n_people = len(out['people']); found = [r for r in rows if r['evidence_status'] == 'found']
cov = {'people': n_people, 'cells': len(rows), 'found': len(found), 'missing': len(rows) - len(found),
       'searches_logged': len(searches), 'searches_required': n_people * len(YEARS),
       'page_checked': sum(r['verification'] == 'page_checked' for r in found)}
cov['pairs_with_search'] = len({(s['name'], s['year']) for s in searches if not (s.get('error') or s.get('note'))})
cov['logged_failed'] = sum(1 for s in searches if s.get('error') or s.get('note'))
def cnt(key): 
    c = {}
    for r in found: c[r[key]] = c.get(r[key], 0) + 1
    return c
per_year = {y: sum(r['year'] == y for r in found) for y in YEARS}
per_person = {}
for r in rows: per_person.setdefault(r['name'], [0, 0, 0]); per_person[r['name']][0] += r['evidence_status'] == 'found'; per_person[r['name']][1] += 1
for s in searches:
    if s['name'] in per_person: per_person[s['name']][2] += 1
md = [f"# Research coverage ({out['generated']})", '',
 f"- People: {cov['people']}  | person-year cells: {cov['cells']}",
 f"- Cells with dated evidence: {cov['found']} ({cov['found']/max(1,cov['cells']):.0%}); missing: {cov['missing']}",
 f"- Person-year pairs with >=1 logged search not flagged as failed: {cov['pairs_with_search']} / {cov['searches_required']} required",
 f"- **CAVEAT: the WebSearch quota was exhausted mid-run. Only {cov['logged_failed']} logged queries carry a failure marker, but researcher reports say many more year-searches never ran (est. ~100 of 220 NOT executed). The search log overstates real coverage; treat 'found' counts as the reliable figure.**",
 f"- Total searches logged: {cov['searches_logged']}",
 f"- Evidence verified at page level: {cov['page_checked']} / {cov['found']} (rest snippet-only)",
 f"- Confidence: {cnt('confidence')}", f"- Source type: {cnt('source_type')}", '',
 '## By year', '| Year | Evidence found |', '|---|---|'] + [f"| {y} | {per_year[y]}/{n_people} |" for y in YEARS] + \
 ['', '## By person', '| Person | Found | Searches logged |', '|---|---|---|'] + \
 [f"| {n} | {v[0]}/{v[1]} | {v[2]} |" for n, v in per_person.items()]
if missing_files: md += ['', '## No data file', *[f'- {n}' for n in missing_files]]
if problems: md += ['', '## Validation notes', *[f'- {x}' for x in problems]]
open(D('docs/COVERAGE.md'), 'w').write('\n'.join(md) + '\n')

# xlsx
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
wb = Workbook(); ws = wb.active; ws.title = 'Data'
ws.append(COLS)
for r in rows: ws.append([r.get(c if c != 'concern_score' else 'concern_score') for c in COLS])
for c in ws[1]: c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='333333')
ws.freeze_panes = 'C2'; ws.auto_filter.ref = ws.dimensions
for col, wd in zip('ABCDEFGHIJKLMNO', [20,6,10,8,60,12,8,35,45,14,12,60,10,40,40]): ws.column_dimensions[col].width = wd
for row in ws.iter_rows(min_row=2):
    for c in row: c.alignment = Alignment(wrap_text=True, vertical='top')
pv = wb.create_sheet('Matrix'); pv.append(['Name'] + YEARS)
for p in out['people']:
    m = {r['year']: r['concern_score'] for r in rows if r['name'] == p['name']}
    pv.append([p['name']] + [m.get(y) for y in YEARS])
pv.freeze_panes = 'B2'
cs = wb.create_sheet('Coverage')
for k, v in cov.items(): cs.append([k, v])
cs.append([]); cs.append(['Person', 'Found', 'Cells', 'Searches'])
for n, v in per_person.items(): cs.append([n, *v])
sl = wb.create_sheet('Search log'); sl.append(['name','year','query','n_results_useful'])
for s in searches: sl.append([s['name'], s.get('year'), s.get('query'), s.get('n_results_useful')])
mt = wb.create_sheet('Methodology')
for line in open(D('docs/METHODOLOGY.md'), encoding='utf-8').read().splitlines(): mt.append([line])
mt.column_dimensions['A'].width = 140
wb.save(D('data/ai_risk_sentiment.xlsx'))

# dashboard
tpl = open(D('scripts/dashboard_template.html'), encoding='utf-8').read()
payload = json.dumps({'years': YEARS, 'people': out['people'], 'rows': rows, 'coverage': cov, 'generated': out['generated']}, ensure_ascii=False).replace('</', '<\\/')
open(D('dashboard.html'), 'w', encoding='utf-8').write(tpl.replace('/*__DATA__*/null', payload))
print(json.dumps(cov)); print('\n'.join(problems[:40]) or 'no validation problems')
if missing_files: print('MISSING FILES:', missing_files)
