#!/usr/bin/env python3
"""Inject the verified dataset into presentation/deck_template.html -> presentation/twenty-lights.html.
Only records that pass the same checks as build.py (found + quote + url + score) are used."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
people = json.load(open(os.path.join(ROOT, 'data/people.json')))
recs = []
for p in people:
    d = json.load(open(os.path.join(ROOT, 'data/raw', p['slug'] + '.json')))
    for r in d['records']:
        if r.get('evidence_status') == 'found' and r.get('source_url') and r.get('quote') and r.get('score') is not None:
            recs.append({'n': p['name'], 'y': r['year'], 'd': str(r.get('publication_date') or r['year']), 's': r['score'],
                         'q': r['quote'], 't': r.get('source_title') or '', 'u': r['source_url'], 'c': r.get('confidence'),
                         'v': r.get('verification'), 'k': r.get('source_type'), 'j': (r.get('justification') or '')[:400]})
recs.sort(key=lambda r: (r['n'], r['d']))
tpl = open(os.path.join(ROOT, 'presentation/deck_template.html'), encoding='utf-8').read()
payload = json.dumps(recs, ensure_ascii=False).replace('</', '<\\/')
out = tpl.replace('/*__DATA__*/[]', payload)
assert out != tpl, 'placeholder missing'
open(os.path.join(ROOT, 'presentation/twenty-lights.html'), 'w', encoding='utf-8').write(out)
print(len(recs), 'records ->', 'presentation/twenty-lights.html', len(out), 'bytes')
