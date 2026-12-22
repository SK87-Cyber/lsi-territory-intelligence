"""Freshness dates for what was re-read on Dec 22, 2026: the agencies' letting calendars, South Carolina's programme service,
Tennessee's and Kentucky's product lists. Nothing else is re-dated. Run once from the repo root."""
from lib import *
tpl = load_tpl()
def rep(old, new):
    global tpl
    assert tpl.count(old) == 1, (old[:60], tpl.count(old)); tpl = tpl.replace(old, new)
rep('const BX_READ = "2026-11-29";', 'const BX_READ = "2026-12-22";')
B = get_blob(tpl, 'BX_UPCOMING'); B['MS'].append({"id": "L270126", "date": "2027-01-26", "n": None}); B['TN'].insert(2, {"id": "L261211", "date": "2026-12-11", "n": 1})
tpl = replace_blob(tpl, 'BX_UPCOMING', B)
P = get_blob(tpl, 'PIPE_SNAPSHOT'); P['SC']['asOf'] = 'Dec 22, 2026'; P['SC']['iso'] = '2026-12-22'; tpl = replace_blob(tpl, 'PIPE_SNAPSHOT', P)
C = get_blob(tpl, 'CADENCE'); C['listAsOf']['TN'] = '2026-12-22'; C['listAsOf']['KY'] = '2026-12-22'; tpl = replace_blob(tpl, 'CADENCE', C)
M = get_blob(tpl, 'MFR')
assert M['TN']['list']['date'] == 'print date Oct 8, 2026'; M['TN']['list']['date'] = 'print date Dec 2, 2026'
assert M['KY']['list']['date'].startswith('print-dated Oct 26, 2026'); M['KY']['list']['date'] = 'print-dated Dec 22, 2026; updated daily'
tpl = replace_blob(tpl, 'MFR', M); save_tpl(tpl); print('freshness applied')
