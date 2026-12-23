"""One private offline HTML reader per completed comparison."""

import json
import sys
from html import escape as h
from pathlib import Path

folder = Path("private") / sys.argv[1]
data = json.loads((folder / "reader.json").read_text())
names = list(data["metrics"])
b, a = names[-2:]
retry = None
if folder.name.endswith("-glm"):
    retry = json.loads(
        (folder.with_name(folder.name + "-retry") / "reader.json").read_text()
    )
    recovered = {r["id"]: r["systems"][a] for r in retry["rows"]}
    assert len(recovered) == 98

stats = data["paired"]
delta = stats["delta_chrF"]
low, high = stats["interval95"]
leaves = list(stats["without_chapter"].values())
assert len(leaves) == 7


def table(headers, rows):
    return (
        "<table><thead><tr>"
        + "".join("<th>" + h(x) + "</th>" for x in headers)
        + "</tr></thead><tbody>"
        + "".join(
            "<tr>"
            + "".join(
                f"<{tag}>{h(str(x))}</{tag}>"
                for tag, x in zip(["th"] + ["td"] * (len(r) - 1), r)
            )
            + "</tr>"
            for r in rows
        )
        + "</tbody></table>"
    )


s = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Meyer · B2 translation review</title>
<style>
*{box-sizing:border-box}
:root{--ink:#193338;--teal:#086654;--rust:#9c4527;--fog:#e8eee8;--rule:#c9cabb}
body{margin:28px auto;width:min(94%,1120px);background:#faf9f2;color:var(--ink);font:17px/1.49 Georgia,serif}
h1,h2,h3,p{margin:0}h1,h2,h3{font-weight:400;line-height:1.13;letter-spacing:-.03em}
h1{font-size:clamp(35px,5vw,57px);margin:22px 0 12px}
h2{font-size:31px}h3{font-size:24px}
em{color:var(--rust)}header,footer,.small,table,label,summary,.badge,select,input,button,.tag{font:14px/1.45 system-ui,sans-serif;font-variant-numeric:tabular-nums}
header,.tag,footer{display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap}
header,.tag{border-top:3px solid;padding:11px 0;font-weight:650;font-size:12px;letter-spacing:.1em;text-transform:uppercase}
footer{border-top:1px solid;padding:18px 0}
a,summary{color:var(--teal);cursor:pointer}
.summary{display:grid;grid-template-columns:1.4fr 1fr;gap:20px;margin:18px 0}
aside{background:var(--fog);padding:17px;border-left:3px solid var(--teal)}
p+p,h3+p,h2+p{margin-top:10px}
table{width:100%;border-collapse:collapse;text-align:right}
td,th{padding:10px 4px;vertical-align:middle;border-bottom:1px solid var(--rule)}
th:first-child{text-align:left}
.small,footer{color:#4b6061}
summary{font-weight:650;padding:10px 0}
details{border-block:1px solid var(--rule);margin:12px 0 25px}
details p{margin:10px 0 20px}
.controls{display:flex;flex-wrap:wrap;gap:10px;margin:17px 0 10px}
label{font-weight:600;display:grid;gap:4px;flex:1}
input,select,button{padding:8px;border:1px solid #aeb9af;background:white;color:var(--ink);width:100%;min-width:120px;border-radius:4px}
button{color:var(--teal);cursor:pointer;min-width:0;width:auto}
button:hover{background:#e8eee8}
.count{display:flex;gap:8px;align-items:center;justify-content:space-between;margin:10px 0 20px}
section{margin:24px 0 48px;overflow-wrap:anywhere;scroll-margin:10px}
.tag{color:var(--rust);border-top:2px solid}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:15px;margin-top:16px}
article{background:#efeee5;padding:17px;border-top:3px solid var(--ink)}
article.new{background:var(--fog);border-color:var(--teal)}
article.ref{background:#f7f1e4;border-color:#946a3b}
article.ref:only-child{grid-column:1/-1}
article h3{display:flex;justify-content:space-between;gap:4px;flex-wrap:wrap}
article p{white-space:pre-wrap}
.badge{color:#923e1c;font-weight:620;margin-top:7px}
@media(max-width:800px){.summary,.grid{grid-template-columns:1fr}td,th{padding:8px 2px}table{font-size:12px}article{padding:12px}}
@media(max-width:410px){table{font-size:11px}body{font-size:16px}label{flex:1 1 43%}button{font-size:12px;padding:6px}}
</style></head>
<body><header id="top"><span>Meyer · 1570 · B2</span><span>Private development review</span></header>
<h1>Beyond the <em>twelve passages</em></h1>
<p>98 passages across seven chapters. All scores include the original pilot and all flagged translations. Higher scores indicate closer agreement with the English reference.</p>
<div class="summary"><div>"""
s += table(
    ["Model", "chrF", "chrF++", "BLEU", "Flagged", "At cap"],
    [
        [
            r["model"],
            *[f"{r[k]:.2f}" for k in ("chrF", "chrFpp", "BLEU")],
            r["flagged"],
            r["limits"],
        ]
        for r in data["table"]
        if r["sample"] == "All development"
    ],
)
s += f"""<p class="small">Flagged rows need inspection. Repetition can also occur in the German. The at-cap count includes any passage with a part that reached the output limit.</p></div>
<aside><h3>{a} vs {b}</h3>
<p>Corpus chrF difference <strong>{delta:+.2f}</strong>. The 95% chapter bootstrap interval spans {low:+.2f} to {high:+.2f}.</p>
<p class="small">{stats["outcomes"].get("win", 0)} wins · {stats["outcomes"].get("loss", 0)} losses · {stats["outcomes"].get("tie", 0)} ties by sentence chrF. Leaving out one chapter at a time gives {min(leaves):+.2f} to {max(leaves):+.2f} points.</p></aside></div>"""
samples = {r["sample"]: r["n"] for r in data["table"]}
by = {(r["model"], r["sample"]): r["chrF"] for r in data["table"]}
if retry:
    post = retry["metrics"][a]
    s += f"""<aside><h3>Seven empty first attempts</h3>
<p>The primary GLM run had an 8,192-token budget. Its seven missing answers count as empty translations. A second attempt at 32,768 tokens recovered <a href="#p956">956</a>, <a href="#p1236">1236</a>, <a href="#p1423">1423</a> and <a href="#p1440">1440</a>. <a href="#p954">954</a>, <a href="#p1442">1442</a> and <a href="#p1456">1456</a> stayed empty.</p>
<p class="small">With the four recoveries included, GLM reached {post["chrF"]:.2f} chrF, {post["chrFpp"]:.2f} chrF++ and {post["BLEU"]:.2f} BLEU. Every score includes all 98 passages within its run. The table below breaks out subsets by chrF.</p></aside>"""
s += table(
    ["Passages", "Rows"] + names + (["GLM + retries"] if retry else []),
    [
        [k, n]
        + [f"{by[m, k]:.2f}" for m in names]
        + (
            [
                format(
                    next(
                        x["chrF"]
                        for x in retry["table"]
                        if x["sample"] == k and x["model"] == a
                    ),
                    ".2f",
                )
            ]
            if retry
            else []
        )
        for k, n in samples.items()
        if "_" not in k
    ],
)
s += "<details><summary>Chapter scores and method</summary>"
s += table(
    ["Chapter", "Rows"] + names,
    [
        [k, n] + [f"{by[m, k]:.2f}" for m in names]
        for k, n in samples.items()
        if "_" in k
    ],
)
s += """<p>Each subgroup uses corpus chrF. The pilot deliberately samples fencing terms and movement. For both specialists, rows 1038, 1217 and 1427 were divided at the same boundaries because the OPUS-MT tokenizer exceeded its limit. Each model saw every word. The unsplit subset excludes these rows.</p>
<p>Original German, no tuning, one reference. SacreBLEU 2.5.1. The project evaluator resamples seven chapters 10,000 times with seed 42. A small number of chapters limits interpretation. Check who moves, when, and which way before relying on any translation.</p></details>
<div id="review"><h2>Read the passages</h2>
<div class="controls">
<label>Find text or ID<input type="search" id="query" placeholder="Search…"></label>
<label>Sample<select id="sample"><option value="">All passages</option><option value="new">New passages</option><option value="pilot">Pilot</option><option value="split">Split passages</option></select></label>
<label>Weapon<select id="weapon"><option value="">All weapons</option><option>Sword</option><option>Dusack</option><option>Rapier</option></select></label>
<label>Review<select id="flags"><option value="">All results</option><option value="any">Any flag</option><option value="hit_limit">At cap</option><option value="repetition">Repetition</option><option value="none">Unflagged</option></select></label>
<label>Order<select id="order"><option value="id">Passage ID</option><option value="high">Largest gain</option><option value="low">Largest loss</option></select></label>
</div><div class="count"><span class="small" id="count" aria-live="polite"></span><button id="reset">Reset filters</button></div></div><main>"""
for r in data["rows"]:
    m = r["systems"]
    flags = " ".join(sorted({x for d in m.values() for x in d["flags"]}))
    diff = m[a]["score"] - m[b]["score"]
    i = r["id"]
    if retry and not m[a]["text"]:
        flags += " recovered" if recovered[i]["text"] else " unresolved"
    sample = "pilot" if r["pilot"] else "new"
    split = "split" if r["split"] else ""
    s += f"""<section id="p{i}" data-i="{i}" data-sample="{sample} {split}" data-weapon="{h(r["chapter"].split("_")[0])}" data-flags="{h(flags)}" data-diff="{diff}">
    <div class="tag"><span>{i} · {h(r["chapter"].replace("_Ch", " chapter "))} · {sample} {"· two parts" if split else ""}</span><a href="#review">Filters ↑</a></div>
    <p lang="de">{h(r["de"])}</p><div class="grid">"""
    if retry:
        s += (
            '<article class="ref"><h3>English reference</h3><p>'
            + h(r["en"])
            + "</p></article>"
        )
    for name in reversed(names):
        x = m[name]
        s += f"""<article class="{"new" if name == a else ""}"><h3>{name}<span class="small">{x["score"]:.2f} chrF</span></h3>"""
        if retry and name == a and not x["text"]:
            s += '<div class="badge">Empty at 8,192 tokens · 0 chrF</div>'
            extra = recovered[i]
            if extra["text"]:
                s += f'<p class="small">Separate retry · {extra["score"]:.2f} chrF</p><p class="retry">{h(extra["text"])}</p>'
            else:
                s += "<p>Empty again at 32,768 tokens. The entire completion budget went to reasoning.</p>"
        else:
            if x["flags"]:
                s += (
                    '<div class="badge">'
                    + h(" · ".join(x["flags"]).replace("_", " "))
                    + "</div>"
                )
            s += '<p class="translation">' + h(x["text"]) + "</p>"
        s += "</article>"
    s += "</div>"
    if not retry:
        s += (
            '<article class="ref"><h3>English reference</h3><p>'
            + h(r["en"])
            + "</p></article>"
        )
    s += "</section>"
if retry:
    s = s.replace(
        '<option value="any">Any flag</option>',
        '<option value="any">Any flag</option><option value="recovered">Recovered on retry</option><option value="unresolved">Still empty</option>',
    )
s += """
</main><footer>Private · Joachim Meyer (1570) · Transcription by Michael Chidester · English by Rebecca L. R. Garber (2023) · Wiktenauer revision 168318</footer>
<script>
const el = id => document.getElementById(id);
const rows = [...document.querySelectorAll('main section')];
function update(){
 const term = el('query').value.toLowerCase().trim(), filter = el('flags').value, order = el('order').value;
 let n = 0;
 rows.sort((a,b)=>order==='id'?a.dataset.i-b.dataset.i:((order==='high'?-1:1)*(a.dataset.diff-b.dataset.diff)));
 for(const row of rows){
   const d = row.dataset;
   const flagsOk = !filter || (filter==='none' ? !d.flags : filter==='any' ? !!d.flags : d.flags.split(' ').includes(filter));
   row.hidden = !(flagsOk && d.sample.includes(el('sample').value) && d.weapon.includes(el('weapon').value) && row.textContent.toLowerCase().includes(term));
   if(!row.hidden)n++;
   row.parentElement.append(row);
 }
 el('count').textContent = n+' of '+rows.length+' passages';
}
document.querySelector('.controls').addEventListener('input',update);
document.querySelectorAll('aside a').forEach(x=>x.addEventListener('click',()=>el('reset').click()));
el('reset').addEventListener('click',()=>{document.querySelectorAll('input,select').forEach(x=>{x.value=x.tagName==='SELECT'?x.options[0].value:''});update()});
update();
</script></body></html>"""
(folder / "report.html").write_text(s, encoding="utf-8")
