#!/usr/bin/env python3
"""SCDOT Apparent Bids (pdftotext -layout) -> a contract-level letting delta (every call, every bidder; nothing read for items).
Usage: python3 -I sc_apparent.py <apparent.txt> <SC_YEAR.json> <date e.g. "Dec 8, 2026"> <iso> <out.json>"""
import json, re, sys
txt, yearp, DATE, ISO, out = sys.argv[1:6]
Y = json.load(open(yearp)); cd = {}
for r in Y['all']:
    c = r.get('county') or ''
    if c and r.get('div') and ',' not in c: cd.setdefault(c, r['div'])
t = open(txt, encoding='utf-8').read()
parts = re.split(r'Call order:\s*(\d+)\s+Proposal:\s*(\S+)', t)
rows = []
for i in range(1, len(parts), 3):
    call, prop, body = parts[i], parts[i + 1], parts[i + 2]
    cty = re.search(r'Count(?:y|ies):\s*(.+)', body).group(1).strip()
    desc_block = body.split('Bidder ', 1)[0].split(cty, 1)[1]
    desc = ' '.join(desc_block.split()).replace('/n', ' ')
    bids = [[n.strip(), float(a.replace(',', ''))] for n, a in re.findall(r'^\s*(\S.*?)\s{2,}\S+\s+\$([\d,]+\.\d{2})\s*$', body, re.M)]
    bids.sort(key=lambda b: b[1])
    if not bids:
        print('no bids, skipped:', call, prop, ' '.join(body.split())[:160]); continue
    first = cty.split(',')[0].strip()
    rows.append({'id': prop, 'call': call, 'tip': prop, 'county': cty, 'div': cd.get(first), 'desc': desc, 'let': DATE,
                 'low': bids[0][0], 'lowAmt': bids[0][1], 'bidders': bids, 'cls': 'UNKNOWN', 'award': 'apparent', 'reconciled': None})
L = {'id': 'L' + ISO[2:4] + ISO[5:7] + ISO[8:10], 'date': DATE, 'iso': ISO, 'n': len(rows), 'low': round(sum(r['lowAmt'] for r in rows), 2),
     'bids': sum(len(r['bidders']) for r in rows), 'awarded': 0, 'awardArtifact': False, 'tc': None, 'ac': None, 'read': 0, 'lr': True, 'ubt': False}
json.dump({'letting': L, 'all': rows, 'lighting': [], 'shared': []}, open(out, 'w'), indent=1)
print(L); print('no district for', [r['county'] for r in rows if r['div'] is None])
for r in rows:
    if re.search(r'light|illum', r['desc'], re.I): print('TITLE NAMES LIGHTING', r['id'], r['county'], r['desc'], r['lowAmt'])
