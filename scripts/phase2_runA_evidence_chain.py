"""Run A review: recommendation-free evidence document for one dependency chain of pair items.

A chain = all pair items connected through shared records (closed under sharing; verified here). The
document shows: the record groups of the chain (every record with outlet, collection date, headline, URL and
source references), every pair item side by side with complete texts, a side-by-side "consistency
comparison" for every combination of groups that no pair compares directly (transitive SAME decisions can
join them), and the full text of any text-quality or event-relevance item that involves a chain record.

No recommendation, confidence, algorithm score or selection reason is included. An optional, default-off
toggle marks verbatim shared passages (>= 8 words) mechanically.

Usage: python scripts/phase2_runA_evidence_chain.py CHAIN_NAME SEED_PAIR      (e.g. OSCARS P004)
Output (never overwritten): reports/Phase2/run_A_review_evidence/chain_<CHAIN_NAME>_EVIDENCE.html
"""
import hashlib
import html
import re
import sys
from difflib import SequenceMatcher
from itertools import combinations
from pathlib import Path

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
R = Path(__file__).resolve().parents[1]
name, seed = sys.argv[1], sys.argv[2]
OUT = R / "reports/Phase2/run_A_review_evidence"
out = OUT / f"chain_{name}_EVIDENCE.html"
if out.exists():
    sys.exit(f"Refusing to overwrite {out}")
SRC = R / "Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv"
TXT = R / "data/processed/pilot_text_dataset_review_ready.csv"
PK = R / "phase2_v1/02_finalization/run_A_01/review_packets"
assert hashlib.sha256(SRC.read_bytes()).hexdigest().startswith("3f9c81f001a689dc")

src = pd.read_csv(SRC, dtype=str, low_memory=False).set_index("record_id")
txt = pd.read_csv(TXT, dtype=str, low_memory=False).drop_duplicates("url").set_index("url")
pr = pd.read_excel(PK / "01_PAIR_REVIEW_BLIND.xlsx", sheet_name="Review", dtype=str)
tq = pd.read_excel(PK / "02_TEXT_QUALITY_REVIEW.xlsx", sheet_name="Review", dtype=str)
er = pd.read_excel(PK / "03_EVENT_RELEVANCE_REVIEW.xlsx", sheet_name="Review", dtype=str)


def side(r, s):
    return frozenset(r[f"article_{s}_record_ids"].split(";"))


def norm(x):
    return re.sub(r"\s+", " ", str(x).lower()).strip()


def body(rid):
    return str(txt.at[src.at[rid, "url"], "text"])


# ------------------------------------------------ chain = connected component over shared records
par = {}


def find(x):
    par.setdefault(x, x)
    while par[x] != x:
        par[x] = par[par[x]]
        x = par[x]
    return x


for _, r in pr.iterrows():
    for g in (side(r, "A"), side(r, "B")):
        for rid in g:
            par[find(rid)] = find(r.pair_id)
chain = pr[[find(p) == find(seed) for p in pr.pair_id]]
groups = sorted({g for _, r in chain.iterrows() for g in (side(r, "A"), side(r, "B"))}, key=lambda g: min(map(int, g)))
gid = {g: f"G{i + 1}" for i, g in enumerate(groups)}
recs = {x for g in groups for x in g}
# verification
assert sum(len(g) for g in groups) == len(recs), "a record belongs to two different groups"
others = pr[~pr.pair_id.isin(chain.pair_id)]
assert not any(recs & (side(r, "A") | side(r, "B")) for _, r in others.iterrows()), "chain not closed"
for g in groups:
    assert len({norm(body(i)) for i in g}) == 1, f"{gid[g]}: bodies differ within group"
for _, r in chain.iterrows():
    for s in "AB":
        assert r[f"article_{s}_text"] == body(sorted(side(r, s), key=int)[0]), f"{r.pair_id}{s} packet text incomplete"
compared = {frozenset([side(r, "A"), side(r, "B")]): r.pair_id for _, r in chain.iterrows()}
uncompared = [(a, b) for a, b in combinations(groups, 2) if frozenset([a, b]) not in compared]
tq_items = [r for _, r in tq.iterrows() if recs & set(r.record_ids.split(";"))]
er_items = [r for _, r in er.iterrows() if recs & set(r.record_ids.split(";"))]

# ------------------------------------------------ html helpers
CSS = """
:root{--bg:#fff;--fg:#1b1b1b;--mut:#5b5b5b;--line:#d0d0d0;--a:#eef4ff;--b:#fff6ea;--hl:#fff0a8;--card:#fafafa}
@media (prefers-color-scheme:dark){:root{--bg:#161616;--fg:#e8e8e8;--mut:#a8a8a8;--line:#3a3a3a;--a:#1c2533;--b:#2e2618;--hl:#5a4d00;--card:#1e1e1e}}
body{background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,Segoe UI,Arial,sans-serif;margin:0 auto;max-width:1400px;padding:16px}
h1{font-size:22px}h2{font-size:19px;margin-top:36px;border-bottom:2px solid var(--line);padding-bottom:4px}
h3{font-size:15px;margin:14px 0 6px}table{border-collapse:collapse;width:100%;margin:6px 0 10px;font-size:13px}
th,td{border:1px solid var(--line);padding:4px 6px;text-align:left;vertical-align:top}th{background:var(--card)}
td.url{word-break:break-all}.mut{color:var(--mut)}.cols{display:grid;grid-template-columns:1fr 1fr;gap:12px}
@media (max-width:800px){.cols{grid-template-columns:1fr}}
.txt{white-space:pre-wrap;border:1px solid var(--line);padding:10px;max-height:70vh;overflow:auto;font-size:14px}
.A{background:var(--a)}.B{background:var(--b)}mark{background:transparent;color:inherit}body.hl mark{background:var(--hl)}
.note{background:var(--card);border-left:4px solid var(--line);padding:8px 12px;margin:10px 0}
.bar{position:sticky;top:0;background:var(--bg);padding:6px 0;border-bottom:1px solid var(--line);z-index:2}.bar a{margin-right:8px}
"""


def mark_shared(ta, tb):
    wa = [(m.start(), m.end(), m.group().lower()) for m in re.finditer(r"\w+", ta)]
    wb = [(m.start(), m.end(), m.group().lower()) for m in re.finditer(r"\w+", tb)]
    sm = SequenceMatcher(None, [w[2] for w in wa], [w[2] for w in wb], autojunk=False)
    sa, sb = [], []
    for m in sm.get_matching_blocks():
        if m.size >= 8:
            sa.append((wa[m.a][0], wa[m.a + m.size - 1][1]))
            sb.append((wb[m.b][0], wb[m.b + m.size - 1][1]))

    def render(t, spans):
        o, pos = [], 0
        for s, e in sorted(spans):
            o += [html.escape(t[pos:s]), "<mark>", html.escape(t[s:e]), "</mark>"]
            pos = e
        return "".join(o + [html.escape(t[pos:])])
    return render(ta, sa), render(tb, sb)


def rid0(g):
    return sorted(g, key=int)[0]


def group_table(g):
    rows = "".join(
        f"<tr><td>{i}</td><td>{html.escape(str(src.at[i, 'domain']))}</td>"
        f"<td>{html.escape(str(txt.at[src.at[i, 'url'], 'date']))}</td><td>{html.escape(str(src.at[i, 'title']))}</td>"
        f"<td class='url'>{html.escape(str(src.at[i, 'url']))}</td></tr>" for i in sorted(g, key=int))
    note = (f"<p class='mut'>All {len(g)} records in {gid[g]} have the identical body text (after lower-casing and "
            f"collapsing whitespace); headlines and URLs may differ. The body is shown once.</p>" if len(g) > 1 else "")
    return (f"<h3>{gid[g]}: {len(g)} record{'s' if len(g) > 1 else ''} · body {len(body(rid0(g)).split()):,} words</h3>"
            "<table><tr><th>record</th><th>outlet (domain)</th><th>date (collection data)</th><th>headline</th>"
            f"<th>URL</th></tr>{rows}</table>{note}")


def compare(ga, gb, anchor, title, extra=""):
    ha, hb = mark_shared(body(rid0(ga)), body(rid0(gb)))
    return (f"<h2 id='{anchor}'>{title}</h2>{extra}" + group_table(ga) + group_table(gb) +
            f"<div class='cols'><div><h3>{gid[ga]} — full text</h3><div class='txt A'>{ha}</div></div>"
            f"<div><h3>{gid[gb]} — full text</h3><div class='txt B'>{hb}</div></div></div>")


# ------------------------------------------------ document
nav = (" ".join(f"<a href='#{p}'>{p}</a>" for p in chain.pair_id) + " · " +
       " ".join(f"<a href='#c{i}'>C{i}</a>" for i in range(1, len(uncompared) + 1)) + " · " +
       " ".join(f"<a href='#{r.item_id}'>{r.item_id}</a>" for r in tq_items + er_items))
H = [f"<h1>Run A — {name.title()} chain: blind review evidence</h1>",
     "<p class='mut'>Recommendation-free evidence. No proposed decision, confidence, algorithm score or selection "
     "reason. Every text is complete and identical to the review packet and to the text source. Dates are as "
     "recorded in the collection data (GDELT), not necessarily publication times.</p>",
     "<div class='bar'><label><input type='checkbox' onchange=\"document.body.classList.toggle('hl',this.checked)\"> "
     f"Mark verbatim shared passages (≥ 8 words, mechanical)</label><br>{nav}</div>",
     "<h2 id='overview'>Chain structure</h2>",
     f"<p>{len(chain)} pair items · {len(groups)} record groups · {len(recs)} records · event(s) "
     f"{', '.join(sorted({src.at[x, 'event_id'] for x in recs}))}. The chain is closed: no other pair item uses any of "
     "these records. No chain record is grouped automatically with any record outside the chain.</p>",
     "<table><tr><th>group</th><th>records</th><th>pair items it appears in</th></tr>" +
     "".join(f"<tr><td>{gid[g]}</td><td>{';'.join(sorted(g, key=int))}</td><td>"
             f"{', '.join(p for k, p in compared.items() if g in k)}</td></tr>" for g in groups) + "</table>",
     "<table><tr><th>pair item</th><th>compares</th></tr>" +
     "".join(f"<tr><td>{r.pair_id}</td><td>{gid[side(r, 'A')]} vs {gid[side(r, 'B')]}</td></tr>"
             for _, r in chain.iterrows()) + "</table>",
     "<div class='note'><b>Consistency.</b> SAME_UNDERLYING_ARTICLE decisions are transitive when units are formed. "
     f"{len(uncompared)} group combinations are not compared by any pair item: "
     + ", ".join(f"{gid[a]}–{gid[b]}" for a, b in uncompared) +
     ". Their full texts are in C1–C" + str(len(uncompared)) + " for reference; they are not separate decision items. "
     "If your pair decisions would join two groups through other pairs, check the corresponding C comparison.</div>"]
if tq_items or er_items:
    H.append("<div class='note'><b>Related review items.</b> " + "; ".join(
        f"{r.item_id} ({'text quality' if r.item_id.startswith('T') else 'event relevance'}) concerns record(s) "
        f"{r.record_ids}" for r in tq_items + er_items) + ". They are included at the end of this document.</div>")
H.append("<h2>Record groups</h2>" + "".join(group_table(g) for g in groups) +
         "<p class='mut'>Source references: record metadata from "
         "<code>Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv</code> (record_id, domain, title, url); "
         "body text and date from <code>data/processed/pilot_text_dataset_review_ready.csv</code> (joined on url).</p>")
for _, r in chain.iterrows():
    H.append(compare(side(r, "A"), side(r, "B"), r.pair_id,
                     f"{r.pair_id}: {gid[side(r, 'A')]} vs {gid[side(r, 'B')]} — decision item"))
for i, (a, b) in enumerate(uncompared, 1):
    H.append(compare(a, b, f"c{i}", f"C{i}: {gid[a]} vs {gid[b]} — consistency comparison (reference, not a decision item)"))
CODES = {"T": "ACCEPTABLE_TEXT; SHORT_TEXT; PAYWALL_OR_TEASER; LIVEBLOG_OR_ROUNDUP; BOILERPLATE_CONTAMINATION; "
              "CORRUPTED_TEXT; UNRESOLVED",
         "E": "RELEVANT_TO_ASSIGNED_EVENT; NOT_RELEVANT_TO_ASSIGNED_EVENT; UNCERTAIN"}
for r in tq_items + er_items:
    ids = r.record_ids.split(";")
    kind = "text-quality" if r.item_id.startswith("T") else "event-relevance"
    q = ("Is this usable article text?" if kind == "text-quality"
         else "Is the article substantively about the assigned event?")
    grp = next((g for g in groups if set(ids) <= g), None)
    H.append(f"<h2 id='{r.item_id}'>{r.item_id}: {kind} item — records {r.record_ids}"
             f"{f' (in {gid[grp]})' if grp else ''}</h2><p>Question: {q} Codes: {CODES[r.item_id[0]]}.</p>")
    H.append(f"<div class='txt A'>{html.escape(body(ids[0]))}</div>")
doc = (f"<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,"
       f"initial-scale=1'><title>Run A {name.title()} chain evidence</title><style>{CSS}</style></head><body>"
       + "".join(H) + "</body></html>")
OUT.mkdir(parents=True, exist_ok=True)
with open(out, "x", encoding="utf-8") as fh:
    fh.write(doc)

# ------------------------------------------------ post-write verification
plain = html.unescape(re.sub(r"</?mark>", "", doc))
texts_ok = all(body(rid0(g)) in plain for g in groups)
records_ok = all(f"<td>{x}</td>" in doc for x in recs)
leak = [w for w in ["QUALIFYING", "BORDERLINE", "containment", "jaccard", "selection_reason", "algorithm_unit",
                    "HIGH", "MEDIUM"] if w in plain]
print("written", out.relative_to(R).as_posix(), f"{out.stat().st_size:,} bytes")
print("pairs:", list(chain.pair_id))
print("groups:", {gid[g]: sorted(g, key=int) for g in groups})
print("uncompared:", [(gid[a], gid[b]) for a, b in uncompared])
print("related items:", [(r.item_id, r.record_ids) for r in tq_items + er_items])
print("all group texts complete in document:", texts_ok, "| all records listed:", records_ok, "| leak terms:", leak)
