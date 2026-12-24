"""Run A pair review: build a recommendation-free evidence document for one batch of pairs.

Contents per pair: every record on each side with outlet (domain), collection date, headline and URL; whether
all records on a side share an identical normalised body; the full body text of each side (complete, never
truncated; verified against the Phase 4 text source). Also: a structural dependency analysis over all 48
pairs (records shared between pairs, chains of pairs that SAME_UNDERLYING_ARTICLE decisions would connect),
and full-text "consistency comparisons" for record groups that are linked only through other pairs.

The document contains no recommendation, no algorithm score and no selection reason. An optional,
default-off toggle marks verbatim shared passages (>= 8 tokens) mechanically.

Usage: python scripts/phase2_runA_evidence_batch.py FIRST_PAIR LAST_PAIR   (e.g. P001 P012)
Output (never overwritten): reports/Phase2/run_A_review_evidence/batchXX_<first>_<last>_EVIDENCE.html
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
first, last = sys.argv[1], sys.argv[2]
OUT = R / "reports/Phase2/run_A_review_evidence"
SRC = R / "Phase2_Final/BEYOND_ENTROPY_PHASE2_FINAL_DATASET_759_2026-10-25.csv"
assert hashlib.sha256(SRC.read_bytes()).hexdigest().startswith("3f9c81f001a689dc")

src = pd.read_csv(SRC, dtype=str, low_memory=False).set_index("record_id")
txt = pd.read_csv(R / "data/processed/pilot_text_dataset_review_ready.csv", dtype=str, low_memory=False)
txt = txt.drop_duplicates("url").set_index("url")
pr = pd.read_excel(R / "phase2_v1/02_finalization/run_A_01/review_packets/01_PAIR_REVIEW_BLIND.xlsx",
                   sheet_name="Review", dtype=str)
ids = list(pr.pair_id)
batch = pr.iloc[ids.index(first): ids.index(last) + 1]
out = OUT / f"batch{ids.index(first) // 12 + 1:02d}_{first}_{last}_EVIDENCE.html"
if out.exists():
    sys.exit(f"Refusing to overwrite {out}")


def norm(x):
    return re.sub(r"\s+", " ", str(x).lower()).strip()


def body(rid):
    return str(txt.at[src.at[rid, "url"], "text"])


def side(r, s):
    return r[f"article_{s}_record_ids"].split(";")


# ------------------------------------------------ integrity: packet text == full source text
for _, r in batch.iterrows():
    for s in "AB":
        rs = side(r, s)
        assert len({norm(body(i)) for i in rs}) == 1, f"{r.pair_id}{s}: bodies differ within side"
        assert r[f"article_{s}_text"] == body(rs[0]), f"{r.pair_id}{s}: packet text is not the full source text"

# ------------------------------------------------ dependency analysis over all 48 pairs
sides = {}
for _, r in pr.iterrows():
    for s in "AB":
        sides[(r.pair_id, s)] = frozenset(side(r, s))
groups = {}
for k, v in sides.items():
    groups.setdefault(v, []).append(k)
shared_rec = {}
for (p, s), v in sides.items():
    for rid in v:
        shared_rec.setdefault(rid, set()).add(p)
multi = {rid: sorted(ps) for rid, ps in shared_rec.items() if len(ps) > 1}
# graph: node = record group (side), edge = pair
parent = {}


def find(x):
    parent.setdefault(x, x)
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


for _, r in pr.iterrows():
    a, b = frozenset(side(r, "A")), frozenset(side(r, "B"))
    parent[find(a)] = find(b)
comp = {}
for _, r in pr.iterrows():
    comp.setdefault(find(frozenset(side(r, "A"))), []).append(r.pair_id)
chains = [sorted(v) for v in comp.values() if len(v) > 1]
batch_ids = set(batch.pair_id)
chains_batch = [c for c in chains if set(c) & batch_ids]

# near-identical record groups in this batch that no pair compares directly (same headline, different pairs)
bg = {}
for _, r in batch.iterrows():
    for s in "AB":
        bg[frozenset(side(r, s))] = (r.pair_id, s)
compared = {frozenset([frozenset(side(r, "A")), frozenset(side(r, "B"))]) for _, r in pr.iterrows()}


def toks(t):
    return re.findall(r"\w+|[^\w\s]", t.lower())


cross = []
for g1, g2 in combinations(bg, 2):
    if frozenset([g1, g2]) in compared or bg[g1][0] == bg[g2][0]:
        continue
    t1, t2 = sorted(g1, key=int)[0], sorted(g2, key=int)[0]
    h1, h2 = norm(src.at[t1, "title"]), norm(src.at[t2, "title"])
    same_event = src.at[t1, "event_id"] == src.at[t2, "event_id"]
    linked = any(find(g1) == find(g2) for _ in [0])
    head_overlap = SequenceMatcher(None, h1, h2).ratio() >= 0.8
    if same_event and (linked or head_overlap):
        cross.append((g1, g2, "linked through other pairs" if linked else "near-identical headlines"))

# ------------------------------------------------ html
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
nav a{margin-right:10px}.bar{position:sticky;top:0;background:var(--bg);padding:6px 0;border-bottom:1px solid var(--line);z-index:2}
"""


def mark_shared(ta, tb):
    """Return html for both texts with verbatim shared passages (>= 8 word tokens) wrapped in <mark>."""
    wa = [(m.start(), m.end(), m.group().lower()) for m in re.finditer(r"\w+", ta)]
    wb = [(m.start(), m.end(), m.group().lower()) for m in re.finditer(r"\w+", tb)]
    sm = SequenceMatcher(None, [w[2] for w in wa], [w[2] for w in wb], autojunk=False)
    spans_a, spans_b = [], []
    for m in sm.get_matching_blocks():
        if m.size >= 8:
            spans_a.append((wa[m.a][0], wa[m.a + m.size - 1][1]))
            spans_b.append((wb[m.b][0], wb[m.b + m.size - 1][1]))

    def render(t, spans):
        out, pos = [], 0
        for s, e in sorted(spans):
            out += [html.escape(t[pos:s]), "<mark>", html.escape(t[s:e]), "</mark>"]
            pos = e
        out.append(html.escape(t[pos:]))
        return "".join(out)
    return render(ta, spans_a), render(tb, spans_b)


def members(rs, label):
    rows = "".join(
        f"<tr><td>{i}</td><td>{html.escape(str(src.at[i, 'domain']))}</td>"
        f"<td>{html.escape(str(txt.at[src.at[i, 'url'], 'date']))}</td>"
        f"<td>{html.escape(str(src.at[i, 'title']))}</td><td class='url'>{html.escape(str(src.at[i, 'url']))}</td></tr>"
        for i in sorted(rs, key=int))
    n = len(rs)
    words = len(body(rs[0]).split())
    same = (f"All {n} records on side {label} have the identical body text (after lower-casing and collapsing "
            f"whitespace); headlines and URLs may differ. The body is shown once." if n > 1 else "")
    return (f"<h3>Side {label}: {n} record{'s' if n > 1 else ''} · body {words:,} words</h3>"
            f"<table><tr><th>record</th><th>outlet (domain)</th><th>date (collection data)</th><th>headline</th><th>URL</th></tr>"
            f"{rows}</table>" + (f"<p class='mut'>{same}</p>" if same else ""))


def comparison(rsA, rsB, anchor, title):
    ha, hb = mark_shared(body(rsA[0]), body(rsB[0]))
    return (f"<h2 id='{anchor}'>{title}</h2>" + members(rsA, "A") + members(rsB, "B") +
            f"<div class='cols'><div><h3>A — full text</h3><div class='txt A'>{ha}</div></div>"
            f"<div><h3>B — full text</h3><div class='txt B'>{hb}</div></div></div>")


dep = ["<h2 id='deps'>Structural dependencies (all 48 pairs)</h2>",
       "<div class='note'>Decisions of <b>SAME_UNDERLYING_ARTICLE</b> are transitive when units are formed: if X "
       "is the same article as Y, and Y as Z, then X, Y and Z become one unit even if X and Z were never compared. "
       "The lists below show where that can happen. They contain no decision.</div>",
       "<h3>Records that appear in more than one pair</h3><table><tr><th>record</th><th>pairs</th></tr>"]
dep += [f"<tr><td>{k}</td><td>{', '.join(v)}</td></tr>" for k, v in sorted(multi.items(), key=lambda x: int(x[0]))]
dep += ["</table><h3>Chains of pairs connected through shared records (involving this batch)</h3><ul>"]
dep += [f"<li>{', '.join(c)}</li>" for c in chains_batch] or ["<li>None</li>"]
dep += ["</ul><h3>Chains elsewhere in the 48 pairs</h3><ul>"]
dep += [f"<li>{', '.join(c)}</li>" for c in chains if not set(c) & batch_ids] or ["<li>None</li>"]
dep += ["</ul>"]
if cross:
    dep += ["<h3>Record groups in this batch that are related but not directly compared by any pair</h3>"
            "<p>Full texts for each are in the <a href='#consistency'>consistency comparisons</a> section. These "
            "are reference material for keeping decisions consistent, not separate decision items.</p><ul>"]
    dep += [f"<li>{bg[g1][0]}-{bg[g1][1]} (records {';'.join(sorted(g1, key=int))}) and {bg[g2][0]}-{bg[g2][1]} "
            f"(records {';'.join(sorted(g2, key=int))}): {why}</li>" for g1, g2, why in cross]
    dep += ["</ul>"]

body_html = [f"<h1>Run A pair review — evidence for {first}–{last}</h1>",
             "<p class='mut'>Recommendation-free evidence document. It contains no proposed decision, confidence or "
             "algorithm score. Full texts are complete and identical to the review packet and the Phase 4 text "
             "source (checked when this file was generated). Dates are as recorded in the collection data "
             "(GDELT), not necessarily the publication time.</p>",
             "<div class='bar'><label><input type='checkbox' onchange=\"document.body.classList.toggle('hl',this.checked)\"> "
             "Mark verbatim shared passages (≥ 8 words, mechanical)</label> · "
             + " ".join(f"<a href='#{p}'>{p}</a>" for p in batch.pair_id) +
             " <a href='#deps'>Dependencies</a>" + (" <a href='#consistency'>Consistency</a>" if cross else "") + "</div>"]
for _, r in batch.iterrows():
    body_html.append(comparison(side(r, "A"), side(r, "B"), r.pair_id, r.pair_id))
body_html += dep
if cross:
    body_html.append("<h2 id='consistency'>Consistency comparisons (reference only, not decision items)</h2>")
    for k, (g1, g2, why) in enumerate(cross, 1):
        body_html.append(comparison(sorted(g1, key=int), sorted(g2, key=int), f"c{k}",
                                    f"C{k}: {bg[g1][0]}-{bg[g1][1]} vs {bg[g2][0]}-{bg[g2][1]} ({why})"))
doc = (f"<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
       f"<title>Run A evidence {first}-{last}</title><style>{CSS}</style></head><body>" + "".join(body_html) + "</body></html>")
OUT.mkdir(parents=True, exist_ok=True)
with open(out, "x", encoding="utf-8") as fh:
    fh.write(doc)

print("written", out.relative_to(R).as_posix(), f"{out.stat().st_size:,} bytes")
print("records in >1 pair:", multi)
print("chains involving batch:", chains_batch)
print("chains elsewhere:", [c for c in chains if not set(c) & batch_ids])
print("cross (related, not compared):", [(bg[a], bg[b], w) for a, b, w in cross])
