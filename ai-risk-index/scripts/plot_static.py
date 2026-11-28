#!/usr/bin/env python3
"""Static small-multiples chart straight from data/raw/*.json (no dashboard build)."""
import json, sys, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
out = sys.argv[1]
people = json.load(open('data/people.json')); Y = list(range(2016, 2027))
data = []
for p in people:
    d = json.load(open(f"data/raw/{p['slug']}.json")); pts = {}
    for r in d['records']:
        if r.get('evidence_status') == 'found' and r.get('source_url') and r.get('quote') and r.get('score') is not None:
            pts[r['year']] = (r['score'], r.get('confidence') == 'low' or r.get('verification') == 'snippet_only')
    data.append((p['name'], pts))
last = lambda pts: pts[max(pts)][0] if pts else -1
data.sort(key=lambda t: -last(t[1]))
n = sum(len(p) for _, p in data)
BLUE, INK, MUT, GRID, BG = '#2a5db0', '#1d1d1b', '#6b6b66', '#e3e3dd', '#fafaf8'
fig, axs = plt.subplots(5, 4, figsize=(13, 11.5), sharex=True, sharey=True, facecolor=BG)
for ax, (name, pts) in zip(axs.flat, data):
    ax.set_facecolor(BG)
    for v in (25, 50, 75): ax.axhline(v, color=GRID, lw=.8, zorder=0)
    ys = sorted(pts)
    run = []
    for y in ys + [None]:
        if y is not None and (not run or y == run[-1] + 1): run.append(y); continue
        if len(run) > 1: ax.plot(run, [pts[k][0] for k in run], color=BLUE, lw=2, zorder=2)
        run = [y] if y is not None else []
    for y in ys:
        low = pts[y][1]
        ax.scatter(y, pts[y][0], s=34, zorder=3, facecolor=BG if low else BLUE, edgecolor=BLUE, lw=1.5)
    ax.set_title(f"{name}  ({len(pts)}/11 yrs)", loc='left', fontsize=10.5, color=INK, fontweight='bold')
    ax.set_ylim(-3, 103); ax.set_xlim(2015.5, 2026.5)
    ax.set_xticks([2016, 2020, 2024]); ax.set_yticks([0, 50, 100])
    ax.tick_params(colors=MUT, labelsize=8.5, length=0)
    for s in ax.spines.values(): s.set_visible(False)
    if not pts: ax.text(.5, .5, 'no evidence found', transform=ax.transAxes, ha='center', color=MUT)
fig.suptitle('Publicly expressed concern about AI risk to humanity, 2016–2026', x=.02, ha='left', fontsize=15, fontweight='bold', color=INK, y=.985)
fig.text(.02, .955, 'Editorial score 0–100 (0 dismisses serious threats · 50 moderate · 100 extreme/urgent). One dated quote per person-year; gaps = no evidence found, never interpolated.',
         fontsize=9.5, color=MUT, ha='left')
fig.text(.02, .012, f'Filled dot = medium/high confidence; hollow = low confidence or snippet-only. Lines join only consecutive years. {n} of 220 person-years have evidence (PROVISIONAL: research still in progress). Sorted by latest score.',
         fontsize=8.5, color=MUT, ha='left')
fig.tight_layout(rect=(0, .03, 1, .945))
fig.savefig(out, dpi=160, facecolor=BG)
