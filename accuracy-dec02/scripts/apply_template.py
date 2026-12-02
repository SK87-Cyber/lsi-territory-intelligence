#!/usr/bin/env python3
"""Build 10.2z: write the accuracy pass into template.html (run from the repository root).
Usage: python3 -I accuracy-dec02/scripts/apply_template.py <AL_YEAR.new.json> <AL_hist_new.json> <sweep.json>
1 Alabama's year record with Section 751 read across all thirteen lettings, and its rule, summary and gap text.
2 One older Alabama contract the Pricing history lacked (the parser could not add it up before the trainee-hours fix).
3 Each state's "What the read says" lead figures become tokens filled from the record at render time.
4 Arkansas and Mississippi summary sentences that newer lettings had overtaken.
5 Georgia: one contract titled as lighting with no Section 680 line on record is stated, not hidden.
6 The sweep ledger verify.js reads."""
import json, re, sys
al_p, hist_p, sweep_p = sys.argv[1:4]
s = open("template.html", encoding="utf-8").read()
def line(name):
    m = re.search(r"^const %s *= *(\{.*\});?$" % name, s, re.M); assert m, name; return m
def sub1(text, a, b):
    assert text.count(a) == 1, (a[:50], text.count(a)); return text.replace(a, b)

# 1 Alabama
Y = json.load(open(al_p))
Y["lightRule"] = ("a Section 750 Roadway Lighting item (luminaire assemblies, foundations, conduit, conductors, control centers, or the 750Z "
                  "lump-sum Roadway Lighting line) or a Section 751 lighting replacement and removal item (replace, remove, store or reinstall "
                  "roadway luminaires, replace pole wiring, remove pole foundations and conductors)")
Y["callout"] = ("<strong>What the Alabama read says.</strong> {lit} of {read} contracts carried a Section 750 or 751 lighting item — {l2} identified, "
                "{hw} of it hardware and {lump} in lump-sum Roadway Lighting lines whose composition the tabulation does not itemise. {L1} are standalone "
                "lighting contracts let to electrical contractors; the rest ride inside interstate, bridge and widening work. Every contract read is an "
                "awarded one — ALDOT releases a tabulation only after award. Section 751 lines (removing and replacing existing lighting) were read across "
                "all thirteen lettings on December 2, 2026, which added $645,119 in eight contracts. The census bounds published in 3.8b are low-bidder figures.")
Y["gap"] = ("The Jul 31, 2026 tabulation posted in October (11 contracts, all awarded by ALDOT's release rule, no Section 750 item — two conduit-only "
            "contracts listed, not counted). The Aug 28, 2026 tabulation was read in November: 13 contracts, two carrying lighting, one of them the standalone "
            "I-20/59 Exit 89 lighting upgrade in Tuscaloosa County. The Sep 25 and Nov 6, 2026 lettings are bid-opened with no tabulation posted as of "
            "December 2, 2026 — ALDOT posts one only when every project in the letting is awarded or rejected — so they are counted nowhere yet. "
            "Six earlier lettings (Dec 6, 2024 – Jun 27, 2025) were read the same way and sit outside the span.")
r = next(x for x in Y["lighting"] if x["id"] == "20260828008")
r["note"] = sub1(r["note"], "which the Alabama lighting rule did not cover before this letting.", "the section ALDOT uses for replacing and removing existing lighting.")
m = line("AL_YEAR"); s = s[:m.start(1)] + json.dumps(Y, separators=(",", ":"), ensure_ascii=False) + s[m.end(1):]

# 2 Pricing history
m = line("PRICE_HIST"); H = json.loads(m.group(1)); new = json.load(open(hist_p))
for row in new:
    assert all(c["id"] != row["id"] for c in H["AL"]); H["AL"].append(row)
s = s[:m.start(1)] + json.dumps(H, separators=(",", ":"), ensure_ascii=False) + s[m.end(1):]
json.dump(H, open("refresh-nov25/deltas/PRICE_HIST.json", "w"), indent=1, ensure_ascii=False)

# 3 + 4 summaries: lead figures become tokens
def edit(name, pairs, rx=None):
    global s
    m = line(name); t = m.group(1)
    for a, b in pairs: t = sub1(t, a, b)
    if rx:
        n = len(re.findall(rx[0], t)); assert n == 1, (name, n); t = re.sub(rx[0], lambda _: rx[1], t)
    s = s[:m.start(1)] + t + s[m.end(1):]
edit("KY_YEAR", [("28 of 382 read contracts carried a lighting item", "{lit} of {read} read contracts carried a lighting item"),
                 ("$6,782,141 identified, $3,458,437 of it hardware", "{l2} identified, {hw} of it hardware")])
edit("AR_YEAR", [("12 of 212 jobs carried an illumination item, $3,019,428 identified and $1,625,785 of it hardware",
                  "{lit} of {read} jobs carried an illumination item, {l2} identified and {hw} of it hardware"),
                 ("The one sizeable package is the I-57/Hwy 5 interchange at Cabot (Jan 21, 2026; Weaver-Bailey; $983,003 of lighting).",
                  "The largest package is the Interstate 40 and 49 interchange job in Crawford County (Nov 4, 2026; Crossland Construction; $2,626,115 of lighting), "
                  "ahead of the I-57/Hwy 5 interchange at Cabot (Jan 21, 2026; Weaver-Bailey; $983,003).")])
edit("SC_YEAR", [("13 of 264 read contracts carried a lighting item", "{lit} of {read} read contracts carried a lighting item"),
                 ("$5,149,715 identified, $3,279,625 of it light standards and $1,870,090 in", "{l2} identified, {hw} of it light standards and {lump} in")])
edit("TN_YEAR", [("26 of 398 read contracts carried a Section 714 lighting item", "{lit} of {read} read contracts carried a Section 714 lighting item"),
                 ("$12,414,851 identified, $5,283,358 of it hardware", "{l2} identified, {hw} of it hardware"),
                 ("$560,585 in structural", "{lump} in structural"), ("3 are standalone lighting contracts (L1)", "{L1} are standalone lighting contracts (L1)")])
edit("MS_YEAR", [("6 of 184 read contracts carried a lighting item", "{lit} of {read} read contracts carried a lighting item"),
                 ("$5,506,060 identified, $2,766,750 of it lighting assemblies", "{l2} identified, {hw} of it lighting assemblies")],
     rx=(r"The largest (?:(?!The largest).)*? carried no lighting\.",
         "The largest — the I-55 Gluckstadt widening at Madison — was rejected by the Commission on September 8, 2026 (the low bid 48% over estimate), "
         "let again on October 27, 2026 and awarded to T. L. Wallace Construction, carrying $3,758,659 of lighting. The October 27 letting carried two more "
         "lighting contracts (an I-55 overlay in Grenada and Carroll counties, $954,537, awarded; an I-20 overlay in Warren County, $131,685, rejected) and "
         "November 24 one small one (Hinds County, $5,730, apparent)."))

# 5 Georgia: stated, not hidden
m = line("GA_YEAR"); G = m.group(1); assert '"gap"' not in G[-4000:] and G.endswith("}")
gap = ("One contract in the record is titled as lighting and carries no Section 680 line as read: highway lighting upgrades on I-75 at SR 74 in Bibb County, "
       "let June 13, 2025 to American Lighting and Signalization at $2,302,500. Only its $264,110 of Section 682 wire and conduit is listed, uncounted, "
       "until the tabulation is read again.")
s = s[:m.start(1)] + G[:-1] + ',"gap":' + json.dumps(gap, ensure_ascii=False) + "}" + s[m.end(1):]

# render: fill the tokens from the record
a = '${Y.callout||""} ${mfrNote(s)}'; s = sub1(s, a, '${fillRead(Y)} ${mfrNote(s)}')
a = "function mfrNote(s){"
fn = ('/* 10.2z: the lead figures of each state\'s "What the read says" paragraph are filled from the record, so a new letting cannot leave them stale. */\n'
      'function readFigures(Y){ const L=Y.lighting||[], sum=f=>L.reduce((a,x)=>a+(f(x)||0),0), usd=v=>"$"+Math.round(v).toLocaleString("en-US");\n'
      '  return {lit:L.length, read:Y.contractsRead||Y.contracts||(Y.all||[]).length, l2:usd(sum(x=>x.l2)), hw:usd(sum(x=>x.product)), lump:usd(sum(x=>x.split&&x.split.lump)), L1:L.filter(x=>x.cls==="L1").length}; }\n'
      'function fillRead(Y){ const F=readFigures(Y); return String(Y.callout||"").replace(/\\{(lit|read|l2|hw|lump|L1)\\}/g,(m,k)=>F[k]); }\n')
s = sub1(s, a, fn + a)
open("template.html", "w", encoding="utf-8").write(s)

# 6 sweep ledger
sw = json.load(open(sweep_p)); fam = {}
for cid, d in sw.items():
    for ln, (code, q, desc) in d.items(): fam[code[:4]] = fam.get(code[:4], 0) + 1
rec = {}
for c in Y["lighting"]:
    for it in c["items"]: rec[it["code"][:4]] = rec.get(it["code"][:4], 0) + 1
OUT = {"730N": "Section 730 traffic-signal item: the luminaire extension on a signal pole. It holds a light the contract does not buy.",
       "740K": "Section 740 traffic control: temporary work-zone lighting, removed when the job ends.",
       "519A": "Section 519 bridge item: navigation lights for river traffic, bid as a lump sum; not roadway lighting."}
fams = []
for f in sorted(fam):
    if f in OUT: fams.append({"fam": f, "lines": fam[f], "ruling": "out", "reason": OUT[f]})
    elif f == "756A": assert rec.get(f, 0) <= fam[f]; fams.append({"fam": f, "lines": fam[f], "counted": rec.get(f, 0), "ruling": "in beside a 750 or 751 item, otherwise listed as shared"})
    else: assert rec.get(f, 0) == fam[f], (f, rec.get(f), fam[f]); fams.append({"fam": f, "lines": fam[f], "ruling": "in"})
ledger = {"read": "2026-12-02",
          "words": "LIGHTING|LUMINAIRE|HIGH ?MAST|ILLUMINAT|STREET ?LIGHT|LIGHT (POLE|STANDARD)",
          "titles": [
            {"st": "GA", "id": "B1CBA2502084-0", "ruling": "open", "reason": "Titled highway lighting upgrades, five lighting bidders, $2,302,500; no Section 680 line was read. Stated on the Georgia page. Needs the June 13, 2025 tabulation read again."},
            {"st": "KY", "id": "25-1027", "ruling": "unread", "reason": "Titled LIGHTING; one bidder, never in a Unit Bid Tabulation, so its class is UNKNOWN on the page."},
            {"st": "KY", "id": "26-4109", "ruling": "open", "reason": "Titled signs, lighting and signals ($90,500); read with no Section 716 line. To confirm against the March 26, 2026 tabulation."}],
          "documents": {"AL": {"swept": "13 Tabulations of Bids, Jul 25, 2025 to Aug 28, 2026, 246 contracts", "families": fams}},
          "documentsPending": ["NC", "SC", "GA", "MS", "TN", "KY", "AR"]}
json.dump(ledger, open("accuracy-dec02/data/sweep_ledger.json", "w"), indent=1)
print("template written; AL families", {f["fam"]: f["lines"] for f in fams})
