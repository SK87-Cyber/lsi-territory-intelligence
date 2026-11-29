#!/usr/bin/env python3
"""Fetch KYTC's Notice to Contractors for each letting (every part and revision the letting page links) and turn each into text.
Usage: python3 -I ky_fetch_notices.py <work folder> <YYYY-MM-DD> [<YYYY-MM-DD> ...]      (needs pdftotext)
Writes <work>/ntc_<date>_<n>.pdf and .txt, ready for ky_parse_notices.py."""
import html, re, subprocess, sys, time, urllib.parse, urllib.request
work = sys.argv[1]
def get(u):
    for k in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=120).read()
        except Exception:
            if k == 2: raise
            time.sleep(3)
for d in sys.argv[2:]:
    y, m, dd = d.split("-")
    page = get("https://transportation.ky.gov/Construction-Procurement/Pages/Lettings.aspx?letting=%d/%d/%s" % (int(m), int(dd), y)).decode("utf-8", "replace")
    links = sorted({html.unescape(h) for h in re.findall(r'href="(/Construction-Procurement/Publications/[^"]*Notice[^"]*)"', page)})
    for i, h in enumerate(links):
        fn = "%s/ntc_%s_%d.pdf" % (work, d, i + 1)
        open(fn, "wb").write(get("https://transportation.ky.gov" + urllib.parse.quote(h)))
        subprocess.run(["pdftotext", "-layout", fn, fn[:-4] + ".txt"], check=True)
    print(d, [h.split("/")[-1] for h in links])
