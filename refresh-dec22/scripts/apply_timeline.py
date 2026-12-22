"""Timeline tab (the embedded X object): each state's letting series brought level with its year record, past
'next letting' markers dropped, Mississippi's first 2027 date added. Run once from the repo root, after the state scripts."""
import html
from lib import *
TODAY = '2026-12-22'
t = load_tpl(); k = t.index('const X=') + 8
X, _ = json.JSONDecoder().raw_decode(html.unescape(t[k:k + 900000]))
enc = html.escape(json.dumps(X, ensure_ascii=False), quote=True); assert t[k:k + len(enc)] == enc
def row(Y, l):
    rows = [r for r in Y['all'] if r['let'] == l['date']]; lit = [c for c in Y['lighting'] if c['let'] == l['date']]
    return [l['iso'], l['n'], round(l['low']), round(sum(r['lowAmt'] for r in rows if r.get('award') == 'awarded')), round(sum(c['l2'] for c in lit)), len(lit)]
chk = 0
for st in ('TN', 'MS', 'KY', 'SC', 'AL'):
    Y = get_blob(t, st + '_YEAR'); L = X['S'][st]['L']; have = {r[0]: r for r in L}; new = []
    for l in Y['lettings']:
        r = row(Y, l)
        if l['iso'] in have and l['iso'] < '2026-11-01':
            if have[l['iso']] == r: chk += 1
            new.append(have[l['iso']])            # earlier lettings stay exactly as they are
        else:
            if have.get(l['iso']) != r: print(st, 'row', have.get(l['iso']), '->', r)
            new.append(r)
    assert len(new) >= len(L); X['S'][st]['L'] = new
print('earlier rows that the formula reproduces exactly:', chk)
before = len(X['E'])
X['E'] = [e for e in X['E'] if not (e.get('k') == 'let' and e['d'] < TODAY)]
X['E'].append({'s': 'MS', 'd': '2027-01-26', 't': 'next', 'h': 'Next letting', 'x': 'Agency calendar · MDOT letting list, read Dec 22, 2026', 'k': 'let'})
X['E'].sort(key=lambda e: e['d']); first = set()
for e in X['E']:
    if e.get('k') == 'let' and e['h'] in ('Next letting', 'Scheduled letting'):
        e['h'] = 'Scheduled letting' if e['s'] in first else 'Next letting'; first.add(e['s'])
print('events', before, '->', len(X['E']), '; states with a next letting:', sorted(first))
t = t[:k] + html.escape(json.dumps(X, ensure_ascii=False), quote=True) + t[k + len(enc):]; save_tpl(t)
