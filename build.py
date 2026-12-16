"""Builds the static research site from the aggregate JSON files (python build.py)."""
import json, html
from pathlib import Path
e = html.escape
ROOT = Path(__file__).parent
A = json.load(open(ROOT / "sanctions-ownership" / "aggregates.json", encoding="utf-8"))
CTA = "https://tensorust.com/restricted-parties?channel=sanctions-ownership-research"
CSS = """:root{color-scheme:light;--bg:#fff;--fg:#191919;--mut:#666;--line:#e6e6e6;--s1:#257de0;--s2:#f47230;--s3:#00b894}
@media (prefers-color-scheme:dark){:root{color-scheme:dark;--bg:#191919;--fg:#efefef;--mut:#9c9c9c;--line:#333;--s1:#338ced;--s2:#e76624;--s3:#00a888}}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.6 Georgia,'Times New Roman',serif}main{max-width:780px;margin:0 auto;padding:32px 18px 70px}
h1{font:700 30px/1.25 system-ui,sans-serif}h2{font:700 21px/1.3 system-ui,sans-serif;margin-top:38px}h3{font:600 17px system-ui,sans-serif}
.mut{color:var(--mut)}table{border-collapse:collapse;width:100%;font:14px system-ui,sans-serif;margin:10px 0}td,th{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}a{color:var(--s1)}.box{border:1px solid var(--line);border-radius:8px;padding:14px 16px;margin:24px 0;font-family:system-ui,sans-serif}
.bar{display:inline-block;height:10px;border-radius:0 4px 4px 0;vertical-align:middle;margin-right:6px}"""
def table(head, rows, num=()):
    h = "".join(f'<th class="{"n" if i in num else ""}">{e(x)}</th>' for i, x in enumerate(head))
    b = "".join("<tr>" + "".join(f'<td class="{"n" if i in num else ""}">{x}</td>' for i, x in enumerate(r)) + "</tr>" for r in rows)
    return f"<table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>"
def bars(rows, color, unit="Entities"):
    mx = max(v for _, v in rows) or 1
    return table(["", unit], [(e(k), f'<span class="bar" style="width:{max(2, v / mx * 260):.0f}px;background:var({color})"></span>{v}') for k, v in rows])
def page(path, title, desc, body, ld):
    p = ROOT / "public" / path; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title>
<meta name="description" content="{e(desc)}"><link rel="canonical" href="https://research.tensorust.com/{path.replace('index.html','')}">
<meta property="og:type" content="article"><meta property="og:url" content="https://research.tensorust.com/{path.replace('index.html','')}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="https://research.tensorust.com/og.png"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="https://research.tensorust.com/og.png"><script type="application/ld+json">{json.dumps(ld)}</script><style>{CSS}</style></head>
<body><main><p class="mut" style="font-family:system-ui"><a href="/">Tensorust Research</a></p>{body}<p class="mut" style="margin-top:48px;font:13px system-ui">Tensorust LLC. Text and figures CC BY 4.0.</p></main></body></html>""", encoding="utf-8")

g = A["graph"]; R = A["rules"]; o, b, a = R["ofac-50"], R["bis-affiliates"], R["any-list-50"]
LISTS = {"US_DOD_1260H": "DoD Chinese Military Companies (Section 1260H)", "US_DHS_UFLPA": "DHS UFLPA Entity List", "NS-CMIC": "OFAC Non-SDN Chinese Military-Industrial Complex List", "SDN": "OFAC SDN List", "US_FCC_COVERED": "FCC Covered List", "US_BIOSECURE": "BIOSECURE companies of concern", "EL": "BIS Entity List", "US_FAR_889": "FAR 889 covered companies"}
share = g["links_with_stated_share"] / g["ownership_links"] * 100
title = "Who is covered through ownership? OFAC 50 Percent Rule and BIS Affiliates Rule coverage in a joined US list graph"
desc = f"Aggregate statistics on companies covered through ownership under the OFAC 50 Percent Rule and the BIS Affiliates Rule: {o['covered_not_listed']} unlisted companies covered under OFAC's rule, only {share:.0f}% of ownership links state a share. Method and figures."
CIT = f"Tensorust Research (2026). {title}. Version {A['as_of_release']}. Zenodo. https://doi.org/10.5281/zenodo.25208433"
body = f"""<h1>{e(title)}</h1>
<p class="mut" style="font-family:system-ui">Research note, December 14 2026. Data release {e(A['as_of_release'])}. <a href="aggregates.json">Figures as JSON</a>.</p>
<h2>Summary</h2>
<p>A company that is not on a sanctions list can still be blocked because of who owns it. Under OFAC's 50 Percent Rule an entity owned 50 percent or more, directly or indirectly, individually or in the aggregate, by blocked persons is itself blocked. The BIS Affiliates Rule applies the same test to the Entity List and Military End-User List; it is published but suspended, with the suspension extended to 2027-01-10. We joined {g['listed_entities']} listed parties from eight US lists with {g['ownership_links']} ownership links into one graph of {g['entities']:,} entities and ran each rule's test to a fixpoint.</p>
<ul>
<li><b>{o['covered_not_listed']}</b> companies that appear on no list are covered under the OFAC 50 Percent Rule through a stated ownership chain from an SDN-listed owner. Another <b>{o['possibly_covered_share_not_stated']}</b> are owned by an SDN-listed or covered party whose share is not stated, so coverage cannot be decided from the public record alone.</li>
<li>Under the BIS Affiliates Rule test (if it resumes as published), <b>{b['covered_not_listed']}</b> companies are covered and <b>{b['possibly_covered_share_not_stated']}</b> are undecided for the same reason.</li>
<li>Only <b>{g['links_with_stated_share']}</b> of {g['ownership_links']} ownership links ({share:.0f}%) state a percentage. The missing share, not the missing link, is what stops a screen from deciding coverage.</li>
<li>Nearly every decided case sits one step from the listed owner ({o['chain_depth'].get('covered at depth 1', 0)} of {o['covered_not_listed']} under OFAC's test). Indirect chains exist ({o['chain_depth'].get('covered at depth 2', 0)} at depth 2) but are rare in public data because intermediate holdings seldom state a share.</li>
</ul>
<h2>Listed parties in the graph</h2>
<p>Seed entities by list. An entity on several lists is one node and counts once per list.</p>
{bars(sorted(((LISTS.get(k, k), v) for k, v in g['listed_entities_by_list'].items()), key=lambda x: -x[1]), '--s1')}
<p class="mut">The OFAC and BIS counts are the parties on those lists that connect to the graph (the same entity on another list, or an owner found in an ownership record), not the full SDN List or Entity List. Figures below are therefore lower bounds for those two lists.</p>
<h2>Ownership evidence</h2>
{bars(sorted(g['links_by_evidence'].items(), key=lambda x: -x[1]), '--s2', 'Links')}
<p>Every link keeps its source document and, where the source gives one, the percentage. Control without stated ownership (contractual control of a variable interest entity, for example) is recorded but never counted toward 50 percent, following OFAC FAQ 398.</p>
<h2>Coverage by rule</h2>
{table(["Rule", "Status", "Covered, not listed", "Undecided (share not stated)", "Under 50%", "Control only"], [
 ("OFAC 50 Percent Rule", "in force", o['covered_not_listed'], o['possibly_covered_share_not_stated'], o['under_50'], o['control_only']),
 ("BIS Affiliates Rule", "suspended to 2027-01-10", b['covered_not_listed'], b['possibly_covered_share_not_stated'], b['under_50'], b['control_only']),
 ("50% test under any of the eight lists (screening signal)", "not a legal rule", a['covered_not_listed'], a['possibly_covered_share_not_stated'], a['under_50'], a['control_only'])], num=(2, 3, 4, 5))}
<p>The last row applies the same aggregate 50 percent test with any listed party as owner. No regulation does this for the procurement and supply-chain lists (Section 1260H, FAR 889, FCC Covered List, UFLPA, BIOSECURE), and OFAC's rule does not apply to entities listed only on the NS-CMIC List (OFAC FAQ 857). It is a screening signal: {a['covered_not_listed']} companies sit 50 percent or more under a party on one of these lists, and {a['possibly_covered_share_not_stated']} more are reported subsidiaries whose share is not stated.</p>
<h3>Chain depth (OFAC 50 Percent Rule)</h3>
{table(["Outcome and steps from the listed owner", "Entities"], sorted(o['chain_depth'].items()), num=(1,))}
<h3>Where OFAC-covered companies are incorporated</h3>
{table(["Jurisdiction (ISO code)", "Covered, not listed"], sorted(o['covered_by_jurisdiction_top'].items(), key=lambda x: -x[1]), num=(1,))}
<h2>Method</h2>
<ol>
<li><b>Seeds.</b> Every record on the Section 1260H list, the FAR 889 list, the FCC Covered List, the UFLPA Entity List and the BIOSECURE list, as published in the daily open dataset of those lists (CC BY 4.0), plus the same entities' entries on OFAC lists where names and identifiers match.</li>
<li><b>Ownership links.</b> Parent-child links from three kinds of public record: subsidiaries named in the list notice itself, public legal-entity ownership registry records, and subsidiary lists that listed parents file with a securities regulator, which give a share and a place of incorporation for each subsidiary. Federal award recipient parentage adds US-registered entities. Duplicate links between the same two entities count once, at the largest stated share.</li>
<li><b>Test.</b> For each rule, owners on that rule's lists start as covered. An entity becomes covered when covered owners hold 50 percent or more in aggregate; the test repeats until nothing changes, so coverage flows down chains (OFAC FAQ 401). An entity with a covered owner of unstated share is "undecided". Control without ownership never covers.</li>
<li><b>Limits.</b> Public records state shares for a minority of links, registries lag corporate changes, and the OFAC and BIS seed sets cover only the parties that connect to this graph. Every figure is evidence, not a legal determination, and an undecided entity is not cleared.</li>
</ol>
<h2>Rule texts</h2>
<ul>
<li>OFAC, <a href="https://ofac.treasury.gov/faqs/topic/1521">Entities Owned by Blocked Persons (50% Rule)</a>; FAQs <a href="https://ofac.treasury.gov/faqs/398">398</a>, <a href="https://ofac.treasury.gov/faqs/401">401</a>, <a href="https://ofac.treasury.gov/faqs/857">857</a>.</li>
<li>BIS, <a href="https://www.federalregister.gov/documents/2025/09/30/2025-19001/expansion-of-end-user-controls-to-cover-affiliates-of-certain-listed-entities">Expansion of End-User Controls To Cover Affiliates of Certain Listed Entities</a> (Federal Register, September 30 2025) and <a href="https://www.federalregister.gov/documents/2026/11/09/2026-22793/extension-of-the-suspension-of-expansion-of-end-user-controls-for-affiliates-of-certain-listed">Extension of the Suspension</a> (November 9 2026).</li>
</ul>
<div class="box"><b>Screen a counterparty or a vendor file.</b> The Tensorust Restricted Parties premium feed returns, for any company, whether it is covered under each rule, the aggregate share held by covered owners, and the path from the listed party edge by edge with the source of each share, updated with every list release. <a href="{CTA}">See plans</a>.</div>
<h2>Cite</h2><p style="font-family:system-ui;font-size:14px">{e(CIT)}</p>"""
ld = {"@context": "https://schema.org", "@type": "ScholarlyArticle", "headline": title, "datePublished": "2026-12-14", "author": {"@type": "Organization", "name": "Tensorust LLC"}, "publisher": {"@type": "Organization", "name": "Tensorust LLC", "url": "https://tensorust.com"}, "license": "https://creativecommons.org/licenses/by/4.0/", "url": "https://research.tensorust.com/sanctions-ownership/", "description": desc,
      "isBasedOn": {"@type": "Dataset", "name": "Aggregate ownership coverage statistics", "url": "https://research.tensorust.com/sanctions-ownership/aggregates.json"}}
page("sanctions-ownership/index.html", title, desc, body, ld)
import shutil; shutil.copy(ROOT / "sanctions-ownership" / "aggregates.json", ROOT / "public" / "sanctions-ownership" / "aggregates.json")

# ---- throng LCB results ----
S = json.load(open(ROOT / "throng-lcb" / "summary.json", encoding="utf-8"))
M = S["meta"]; SU = {s["run"]: s for s in S["summary"]}
h, so, la, ls_ = SU["lcb-1214b-haiku"], SU["lcb-1214b-sonnet"], SU["lcb-1214b-ladder"], SU["lcb-1214b-ladderstress"]
TT = "Haiku solved more LiveCodeBench v6 AtCoder tasks than Sonnet at a quarter of the cost: Claude Code vs throng's verified cost ladder"
TD = f"30 LiveCodeBench v6 AtCoder tasks, four arms: Claude Code + Haiku solved {h['solved']}/30, throng's ladder {la['solved']}/30, Claude Code + Sonnet {so['solved']}/30. Per-task results, answers, costs and false-done counts."
rowsS = [(e(s["arm"]), f"{s['solved']}/{s['n']}", f"{s['wilson95'][0]*100:.0f}-{s['wilson95'][1]*100:.0f}%", f"{s['false_done']} of {s['answered']}", f"${s['cost_usd_per_task']:.4f}", f"${s['cost_usd_per_solved']:.4f}", f"{s['latency_p50_s']}", f"{s['tokens_per_task']:,}") for s in S["summary"]]
rowsP = [(e(p["a"]), e(p["b"]), p["a_only"], p["b_only"], p["sign_test_p"]) for p in S["paired"]]
TB = f"""<h1>{e(TT)}</h1>
<p class="mut" style="font-family:system-ui">Benchmark results, December 14 2026. throng {e(M['throng_version'])}, suite {e(M['suite'])} (blake3 <code>{e(M['suite_hash'][:16])}</code>). <a href="summary.json">Summary JSON</a> &middot; <a href="results.jsonl">Per-task results with answers</a> &middot; <a href="https://huggingface.co/datasets/tensorust/throng-lcb-v6-cost-ladder">Hugging Face</a> &middot; DOI <a href="https://doi.org/10.5281/zenodo.25208437">10.5281/zenodo.25208437</a>.</p>
<h2>Result</h2>
<p>On 30 LiveCodeBench v6 AtCoder problems (medium and hard, stdin/stdout, hidden tests), Claude Code with Haiku solved {h['solved']}, Claude Code with Sonnet solved {so['solved']}, and throng's verified cost ladder solved {la['solved']}. Haiku cost ${h['cost_usd_per_task']:.4f} per task against Sonnet's ${so['cost_usd_per_task']:.4f}. Sonnet said "done" with a wrong answer {so['false_done']} times out of 30; Haiku {h['false_done']} time.</p>
{table(["Arm", "Solved", "95% Wilson", "False done", "$ per task", "$ per solved", "p50 s", "Tokens per task"], rowsS, num=(1, 3, 4, 5, 6, 7))}
<h2>Paired by task</h2>
<p>The same 30 tasks ran in every arm. "A only" counts tasks A solved and B did not. With 30 tasks, none of the gaps clears p &lt; 0.05 on an exact sign test; Haiku over Sonnet (5 to 0) comes closest.</p>
{table(["A", "B", "A only", "B only", "Sign test p"], rowsP, num=(2, 3, 4))}
<h2>What it says</h2>
<ul>
<li><b>Try the cheap model first.</b> On these tasks the smaller model was not the weaker one, and it cost about a quarter as much per task.</li>
<li><b>The ladder did not beat Haiku alone here.</b> The ladder's first rung is the same Haiku session, so on a run where Haiku passes the public sample tests almost every time, the ladder rarely escalates. Its 3-task gap to the Haiku arm is within run-to-run variance of independent Haiku sessions (sign test p = 0.25); this run does not show the ladder adding or costing accuracy.</li>
<li><b>Public sample tests are weak verifiers.</b> The ladder's remaining wrong answers passed the samples and failed hidden edge cases. The ladder-stress arm adds a brute-force cross-check on 30 random small inputs; in this run it solved one task the ladder run missed and missed one the ladder run solved.</li>
<li><b>False "done" is the number to watch.</b> Every arm reports how often it handed back an answer that fails the hidden tests: Sonnet {so['false_done']}, the ladder arms {la['false_done']} each, Haiku {h['false_done']}.</li>
</ul>
<h2>Method</h2>
<ol>
<li><b>Suite.</b> 30 AtCoder problems from LiveCodeBench code_generation_lite test6 (problems dated January to April 2025), stdin/stdout, built by <code>bench/eval/lcb/build.py</code> in the <a href="https://github.com/Mattbusel/throng">throng repository</a>. Hidden tests are never shown to an arm; public sample tests may be.</li>
<li><b>Arms.</b> Single agent: one Claude Code session (model haiku or sonnet), up to 40 turns. Ladder: Haiku first; throng runs the answer on the public tests and escalates to Sonnet with the failure only if they fail. Ladder-stress: a ladder answer must also match a brute force, itself checked on the samples, on 30 random small inputs.</li>
<li><b>Budget.</b> ${M['budget_usd_per_task']:.0f} per task, session timeout {M['session_timeout_s']} s, {M['parallel']} runs in parallel on one Windows PC (latency includes queueing). Costs are the dollar costs Claude Code reports per session.</li>
<li><b>Scoring.</b> A task passes when the last Python block prints the expected output on every hidden test, run with <code>python -E</code>. "False done" = an answer returned that fails. Each row in results.jsonl has the answer text and the blake3 hash of the original output file; <code>throng eval rescore</code> re-checks any row.</li>
<li><b>Excluded run.</b> An earlier run the same day (lcb-1214) used a checker that ran Python with <code>-I</code>, which hid user site-packages; answers importing numpy, which the session prompt offers, failed. It was fixed (throng commit 89f922a) and that run is not reported.</li>
</ol>
<p class="mut">One run per arm, one machine, 30 tasks: one task is 3.3 points. Answer text has the local user name replaced in file paths that models mentioned in prose.</p>
<div class="box"><b>Run the ladder on your own repo.</b> throng runs coding agents cheapest-first and hands back only changes your tests verify. <a href="https://throng.tensorust.com/?channel=throng-benchmark">throng.tensorust.com</a>.</div>"""
ldT = {"@context": "https://schema.org", "@type": "Dataset", "name": "throng LiveCodeBench v6 AtCoder cost-ladder head-to-head", "description": TD, "url": "https://research.tensorust.com/throng-lcb/", "license": "https://creativecommons.org/licenses/by/4.0/", "creator": {"@type": "Organization", "name": "Tensorust LLC"}, "datePublished": "2026-12-14",
       "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": "https://research.tensorust.com/throng-lcb/summary.json"}, {"@type": "DataDownload", "encodingFormat": "application/jsonl", "contentUrl": "https://research.tensorust.com/throng-lcb/results.jsonl"}]}
page("throng-lcb/index.html", TT, TD, TB, ldT)
for f in ("summary.json", "results.jsonl"): shutil.copy(ROOT / "throng-lcb" / f, ROOT / "public" / "throng-lcb" / f)

# ---- home, sitemap, robots ----
items = [("sanctions-ownership/", title, desc), ("throng-lcb/", TT, TD), ("https://prices.tensorust.com/index", "LLM Price Index: API price per million tokens by capability tier", "Monthly matched-model index of LLM API prices, with open data on Hugging Face, Kaggle and GitHub.")]
page("index.html", "Tensorust Research", "Research notes, benchmarks and open datasets from Tensorust.", "<h1>Tensorust Research</h1>" + "".join(f'<h2><a href="{u}">{e(t)}</a></h2><p>{e(d)}</p>' for u, t, d in items), {"@context": "https://schema.org", "@type": "WebSite", "name": "Tensorust Research", "url": "https://research.tensorust.com/"})
# Dec 16 2026: the home page is the identity page in home.html (headline, proof strip, story angles); og.png is its 1200x630 card.
if (ROOT / "home.html").exists(): (ROOT / "public" / "index.html").write_text((ROOT / "home.html").read_text(encoding="utf-8"), encoding="utf-8")
shutil.copy(ROOT / "og.png", ROOT / "public" / "og.png")
(ROOT / "public" / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>https://research.tensorust.com/{p}</loc><lastmod>2026-12-14</lastmod></url>" for p in ("", "sanctions-ownership/", "throng-lcb/")) + "</urlset>\n", encoding="utf-8")
(ROOT / "public" / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: https://research.tensorust.com/sitemap.xml\n", encoding="utf-8")
