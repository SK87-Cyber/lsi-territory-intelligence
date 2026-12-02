#!/usr/bin/env python3
"""Line check for the older contracts read only for the Pricing tab (PRICE_HIST), Build 10.2z.

Usage: python3 -I hist_line_check.py <PRICE_HIST.json> <report.json> ST=<dir> [ST=<dir> ...]
  <dir> holds that state's source tabulations as kept from the history read: pdftotext -layout .txt files, PDFs
  (converted here when no .txt sits beside them) or NCDOT .xls workbooks.

These contracts kept only their lighting lines, so they cannot be re-added to a printed contract total. This check is
the next best thing and is format-independent: for every kept line and every bidder, the unit price on record and
quantity x unit price must BOTH be printed within three lines of each other somewhere in that state's tabulations.
A misread unit price fails, because its extension is then printed nowhere beside it. Where an agency prints unit
prices without extensions (Kentucky and Mississippi print one row per item with each bidder's unit price) or the
quantity is 1, the unit price must instead sit on a row that also prints the item's quantity.
"""
import json, re, sys, os, glob, subprocess
from collections import defaultdict
NUM = re.compile(r"(?<![\d.,])\$?\(?(\d{1,3}(?:,\d{3})+|\d+)(\.\d{1,5})?\)?(?![\d,])")
def cents(v): return int(round(v * 100))
def corpus(d):
    lines = []
    for p in sorted(glob.glob(os.path.join(d, "**", "*.pdf"), recursive=True) + glob.glob(os.path.join(d, "**", "*.PDF"), recursive=True)):
        t = os.path.splitext(p)[0] + ".txt"
        if not os.path.exists(t): subprocess.run(["pdftotext", "-layout", p, t], check=False, stderr=subprocess.DEVNULL)
    for t in sorted(glob.glob(os.path.join(d, "**", "*.txt"), recursive=True)):
        for ln in open(t, encoding="utf-8", errors="replace"):
            vals = [cents(float(a.replace(",", "") + (b or ""))) for a, b in NUM.findall(ln)]
            if vals: lines.append(vals)
    xl = sorted(glob.glob(os.path.join(d, "**", "*.xls"), recursive=True))
    if xl:
        import xlrd
        for p in xl:
            for sh in xlrd.open_workbook(p).sheets():
                for r in range(sh.nrows):
                    vals = []
                    for v in sh.row_values(r):
                        if isinstance(v, (int, float)) and not isinstance(v, bool): vals.append(cents(v))
                        elif isinstance(v, str) and len(v) < 24: vals += [cents(float(x.replace(",", "") + (y or ""))) for x, y in NUM.findall(v)]
                    if vals: lines.append(vals)
    idx = defaultdict(list); twice = set()
    for i, vals in enumerate(lines):
        for v in set(vals):
            idx[v].append(i)
            if vals.count(v) > 1: twice.add(v)      # a quantity-1 line prints its unit price and its extension as the same figure
    return idx, twice, len(lines)
def near(a, b, w=3):
    j = 0
    for i in a:
        while j < len(b) and b[j] < i - w: j += 1
        if j < len(b) and abs(b[j] - i) <= w: return True
    return False
def main(hist_p, rep_p, *pairs):
    H = json.load(open(hist_p)); dirs = dict(p.split("=", 1) for p in pairs); rep = {}; bad = 0
    for st, rows in H.items():
        if st not in dirs: rep[st] = {"skipped": "no source directory given"}; print(st, "SKIPPED"); bad += 1; continue
        idx, twice, nlines = corpus(dirs[st]); r = {"contracts": len(rows), "lines": 0, "prices": 0, "ok": 0, "fail": []}
        for c in rows:
            for it in c["items"]:
                r["lines"] += 1
                for who, u in it["prices"].items():
                    r["prices"] += 1; q = it["qty"]; uc = cents(u); ec = int(round(q * u * 100))
                    hit = idx.get(uc, [])
                    how = "ext" if (abs(q - 1) > 1e-9 and any(near(hit, idx.get(e, [])) for e in (ec - 1, ec, ec + 1))) or (abs(q - 1) < 1e-9 and uc in twice) else \
                          "qty" if hit and near(hit, idx.get(cents(q), []), 0) else None
                    if how: r["ok"] += 1; r[how] = r.get(how, 0) + 1
                    else: r["fail"].append({"id": c["id"], "let": c["let"], "code": it.get("code"), "desc": it["desc"][:40], "qty": q, "unit": u, "who": who[:30]})
        rep[st] = r; bad += len(r["fail"])
        print(f"{st}: {r['contracts']} contracts, {r['lines']} lines, {r['ok']} of {r['prices']} bidder prices found as printed: {r.get('ext', 0)} beside their extension, {r.get('qty', 0)} beside their quantity ({nlines} source lines)" + ("" if not r["fail"] else f" -- {len(r['fail'])} NOT FOUND"))
    json.dump(rep, open(rep_p, "w"), indent=1); sys.exit(1 if bad else 0)
if __name__ == "__main__": main(*sys.argv[1:])
