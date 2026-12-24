"""Standalone aggregate report. Never embed translations or prediction rows."""

from html import escape

STYLE = """
*{box-sizing:border-box}
body{margin:0;background:#f6f5ee;color:#192f34;font:16px/1.5 system-ui,sans-serif}
main{width:min(980px,94%);margin:2em auto}
header,section{padding:clamp(16px,3vw,32px);border:1px solid #d6ddd8;background:white}
header{background:#123a3c;color:white;border:0;border-top:5px solid #e8ad60}
h1,h2{font:normal 2.4em/1.15 Georgia,serif;margin:.4em 0}
h2{font-size:1.55em}
p{margin:.5em 0}
small{font-size:.77em;font-weight:650;text-transform:uppercase;letter-spacing:.1em;color:#ffcf90}
section{margin-top:16px}
strong{color:#995112}
.scroll{overflow:auto}
table{width:100%;border-collapse:collapse;white-space:nowrap;font-variant-numeric:tabular-nums}
td,th{padding:.65em .5em;text-align:right;border-bottom:1px solid #dfe6e1}
td:first-child,th:first-child{text-align:left}
th{font-size:.86em;color:#355558}
tr.primary{background:#e5f4ed;font-weight:600}
.axis{min-width:170px;background:linear-gradient(to right,transparent 49.7%,#778b8d 50%,transparent 50.3%)}
.bar{position:relative;height:5px;background:#33756d;border-radius:4px}
.dot{position:absolute;background:#992f10;width:10px;height:10px;top:-3px;border-radius:50%;
transform:translateX(-50%);box-shadow:0 0 0 1px white}
.note,footer{font-size:.91em;color:#526769}
footer{padding:1em;overflow-wrap:anywhere}
@media screen and (max-width:800px){
main{margin:1em auto}h1{font-size:1.9em}
thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(100%)}
table,tbody{display:block}
tr{display:grid;grid-template-columns:1fr auto;align-items:center;padding:10px;
border-top:1px solid #dfe6e1;gap:6px}
td{padding:0;border:0;text-align:left;font-size:.92em}
td:first-child{font-weight:bold;white-space:normal;overflow-wrap:anywhere}
td:nth-child(2){text-align:right;font-weight:bold}
td.axis{grid-column:1/-1;padding:10px 0}
td:last-child{text-align:right}
td:nth-child(4):before{content:"95%  ";font-size:.85em;color:#526769}
.scores tr{display:block}
.scores td{display:flex;justify-content:space-between;font-weight:400}
.scores td:first-child{font-weight:bold}
.scores td:nth-child(2):before{content:"chrF"}
.scores td:nth-child(3):before{content:"chrF++"}
.scores td:nth-child(4):before{content:"BLEU";font:inherit;color:inherit}}
@media print{body{background:white;font-size:11px}main{width:100%;margin:0}
section{break-inside:avoid}header,small{background:white;color:#123a3c}}
"""


def render(result):
    rows = result["conditions"]
    info = next(iter(rows.values()))["paired"]
    title = "Synthetic demonstration" if result["dataset"] == "synthetic" else "Meyer development"
    intro = (
        "Invented passages and systems illustrate scoring behavior."
        if result["dataset"] == "synthetic"
        else "Exploratory results on matched passages."
    )
    summary = escape(result["sensitivity"]["chrF"])
    parts = [
        f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · Reference sensitivity</title><style>{STYLE}</style>
<main><header><small>MR3 &nbsp; / &nbsp; {title}</small>
<h1>Does the translator change the ranking?</h1><p>{intro}</p>
<p>{result["n"]} passages · {len(result["chapters"])} chapters · {result["excluded"]} excluded
· Empty outputs kept ({result["systems"]["baseline"]["empty"]} baseline,
{result["systems"]["candidate"]["empty"]} candidate)</p></header>
<section><h2>Paired chrF differences</h2><p><strong>{summary.capitalize()}</strong></p>
<p>Positive gaps favor the candidate. A dot marks the observed gap.
The bar spans the descriptive 95% chapter interval. The center line marks zero.</p>
<div class="scroll"><table><thead><tr><th>Translation order</th><th>Gap</th>
<th style="text-align:center">Baseline ← 0 → Candidate</th><th>95% interval</th>
<th>Higher score</th></tr></thead><tbody>"""
    ]
    scale = max(
        1, *(abs(x) for r in rows.values() for x in [r["gap"]["chrF"], *r["paired"]["interval95"]])
    )

    def pos(x):
        return 50 + 47 * x / scale

    labels = {key: " → ".join(map(escape, r["order"])) for key, r in rows.items()}
    for key, row in rows.items():
        lo, hi = row["paired"]["interval95"]
        gap = row["gap"]["chrF"]
        parts.append(f"""<tr class="{"primary" if key == "primary" else "row"}">
<td>{labels[key]}</td><td>{gap:+.2f}</td><td class="axis">
<div style="position:relative"><div class="bar" style="left:{pos(lo)}%;width:{pos(hi) - pos(lo)}%"></div>
<span class="dot" style="left:{pos(gap)}%"></span></div></td>
<td>[{lo:+.2f}, {hi:+.2f}]</td><td>{row["winner"]["chrF"]}</td></tr>""")
    parts.append(f"""</tbody></table></div><p class="note">{info["draws"]:,} paired draws ·
seed {info["seed"]}. Few chapters limit precision. Intervals touching zero are inconclusive.</p>""")
    if "primary" in rows:
        change = rows["primary"]["change_from_first"]
        lo, hi = change["interval95"]
        shift = rows["reversed"]["gap_change"]["chrF"]
        parts.append(f"""<p>Adding the second reference changes the gap by
<b>{change["delta_chrF"]:+.2f}</b> compared with {escape(result["first"])} alone
(95% interval [{lo:+.2f}, {hi:+.2f}]). Reversing the joint order shifts the gap by
<b>{shift:+.2f}</b> relative to the highlighted canonical order.</p>""")
    if result["dataset"] == "synthetic" and "primary" in rows:
        parts.append("""<p>One empty answer ties at zero against both translations.
SacreBLEU keeps the first translation on that tie. A longer translation changes the
corpus totals even though the answer stays empty.</p>""")
    parts.append("""</section><section><h2>Corpus scores</h2>
<p>Each cell shows baseline → candidate. Compare rows only within this selection.</p>
<div class="scroll"><table class="scores"><thead><tr><th>Translation order</th><th>chrF</th>
<th>chrF++</th><th>BLEU</th></tr></thead><tbody>""")
    for key, row in rows.items():
        scores = row["scores"]
        cells = "".join(
            f"<td>{scores['baseline'][m]:.2f} → {scores['candidate'][m]:.2f}</td>"
            for m in ("chrF", "chrFpp", "BLEU")
        )
        parts.append(f"<tr><td>{labels[key]}</td>{cells}</tr>")
    parts.append(f"""</tbody></table></div></section><footer>
Selection {escape(result["selection"])} · First reference {escape(result["first"])}
<br>Panel SHA-256 <code>{result["panel_sha256"]}</code>
<br>Passage IDs SHA-256 <code>{result["ids_sha256"]}</code></footer></main></html>""")
    return "\n".join(parts)
