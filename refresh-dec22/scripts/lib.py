"""Shared helpers for the December 22, 2026 refresh: read and replace template blobs, merge a letting
delta into a year record, append letting samples and sources. Usage: imported by apply_*.py."""
import json, re, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'refresh-oct26', 'scripts'))
from patch_blob import find_blob, get_blob, replace_blob
T = os.path.join(ROOT, 'template.html')
def load_tpl(): return open(T, encoding='utf-8').read()
def save_tpl(s): open(T, 'w', encoding='utf-8').write(s)
def J(p): return json.load(open(p))

def merge(Y, D):
    L = D['letting']
    assert not any(l.get('iso') == L['iso'] for l in Y['lettings']), 'letting already in record ' + L['iso']
    Y['lettings'].append(L)
    Y['contracts'] = Y.get('contracts', 0) + L['n']
    if 'contractsRead' in Y: Y['contractsRead'] += L.get('read', L['n'])
    Y['lowBids'] = round(Y.get('lowBids', 0) + L['low'], 2)
    for k in ('lighting', 'shared'):
        if D.get(k): Y.setdefault(k, []).extend(D[k])
    if 'all' in Y and D.get('all'): Y['all'].extend(D['all'])
    Y['span'] = Y['span'].split('–')[0].strip() + ' – ' + L['date']
    return Y

def lets_entry(D, src, note, kind='tab'):
    L = D['letting']; lit = {c['id'] for c in D.get('lighting', [])}
    rows = [{'call': r.get('call', ''), 'id': r.get('tip') or r.get('id'), 'county': r.get('county', ''),
             'desc': (r.get('desc') or '')[:200],
             'bidders': [[b[0], b[1]] for b in r['bidders']] if isinstance(r.get('bidders'), list) else [[r.get('low'), r.get('lowAmt')]],
             'lit': r.get('id') in lit} for r in D['all']]
    return {'date': L['date'], 'iso': L['iso'], 'kind': kind, 'src': '{%s}' % src, 'note': note, 'read': bool(L.get('read')), 'rows': rows}

def sources_span(tpl, sid):
    i = tpl.find('id:"%s"' % sid); assert i > 0, sid
    j = tpl.find('sources:', i); k = tpl.find('[', j)
    depth = 0; ins = False; esc = False; p = k
    while True:
        ch = tpl[p]
        if ins:
            if esc: esc = False
            elif ch == '\\': esc = True
            elif ch == '"': ins = False
        else:
            if ch == '"': ins = True
            elif ch == '[': depth += 1
            elif ch == ']':
                depth -= 1
                if depth == 0: return k, p + 1
        p += 1

def n_sources(tpl, sid):
    a, b = sources_span(tpl, sid); return len(json.loads(tpl[a:b]))

def add_sources(tpl, sid, entries):
    """Append [title, url, role] rows; returns (tpl, index of the first new row)."""
    a, b = sources_span(tpl, sid); arr = json.loads(tpl[a:b]); first = len(arr)
    add = ''.join(',' + json.dumps(e, ensure_ascii=False) for e in entries)
    return tpl[:b - 1] + add + tpl[b - 1:], first
