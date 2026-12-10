# HOW THIS WORKS
# 1. Reads the real result files (results.csv, v2/results.csv, v2/scored_answers.csv, v2/questions.json).
# 2. Draws the two charts as inline SVG (so they follow the site's paper/dark theme and show hover tooltips).
# 3. Builds the per-question appendix table from the scored answers.
# 4. Adds the explainer diagrams from diagrams.py and numbers every "Figure #." caption in order.
# 5. Fills the {{...}} slots in template.html and writes the site page.
# 6. Usage:  python3 writeup/build.py   (from ~/memory-bench)
import csv, json, collections, re
import diagrams
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = Path.home() / "keshavojha11.github.io/memory-bench/index.html"
NAMES = {"supermemory": "Supermemory", "mem0": "Mem0", "baseline_a": "Baseline A (vector search)",
         "baseline_b": "Baseline B (whole chat)"}
ORDER = ["supermemory", "mem0", "baseline_a", "baseline_b"]

v1 = {r["system"]: int(r["score"]) / int(r["out_of"]) * 100 for r in csv.DictReader(open(ROOT / "v1/results.csv"))}
v2rows = {r["system"]: r for r in csv.DictReader(open(ROOT / "v2/results.csv"))}
_tot = collections.Counter(); _n = collections.Counter()
for _r in csv.DictReader(open(ROOT / "v2/scored_answers.csv")):  # exact, not the rounded mean in results.csv
    _tot[_r["system"]] += int(_r["correct"]); _n[_r["system"]] += 1
v2 = {s: _tot[s] / _n[s] * 100 for s in _n}

def dumbbell():
    W, left, right, top, row = 680, 210, 40, 54, 46
    H = top + row * len(ORDER) + 40
    lo, hi = 50, 100
    x = lambda p: left + (p - lo) / (hi - lo) * (W - left - right)
    out = [f'<svg class="viz slide" viewBox="0 0 {W} {H}" role="img" aria-labelledby="f1t f1d" width="100%">',
           '<title id="f1t">Percent correct, short test vs long test</title>',
           '<desc id="f1d">' + "; ".join(f"{NAMES[s]}: {v1[s]:.0f}% short, {v2[s]:.0f}% long" for s in ORDER) + '</desc>',
           f'<circle cx="{left}" cy="18" r="6" class="s-v1"/><text x="{left + 12}" y="22" class="lab">Short test (30 days, 30 questions, 1 run)</text>',
           f'<circle cx="{left}" cy="38" r="6" class="s-v2"/><text x="{left + 12}" y="42" class="lab">Long test (90 days, 60 questions, mean of 3 runs)</text>']
    for t in range(lo, hi + 1, 10):
        out.append(f'<line x1="{x(t):.1f}" x2="{x(t):.1f}" y1="{top}" y2="{H - 34}" class="grid"/>'
                   f'<text x="{x(t):.1f}" y="{H - 16}" class="tick" text-anchor="middle">{t}%</text>')
    for i, s in enumerate(ORDER):
        y = top + row * i + row / 2
        a, b = v1[s], v2[s]
        out.append(f'<text x="{left - 14}" y="{y + 5}" class="lab" text-anchor="end">{NAMES[s]}</text>')
        out.append(f'<line x1="{x(b):.1f}" x2="{x(a):.1f}" y1="{y}" y2="{y}" class="conn">'
                   f'<animate attributeName="x1" from="{x(a):.1f}" to="{x(b):.1f}" dur="1.1s" begin="indefinite" fill="freeze"/></line>')
        out.append(f'<g><title>{NAMES[s]}, short test: {a:.1f}%</title><circle cx="{x(a):.1f}" cy="{y}" r="7" class="s-v1 ring"/></g>')
        out.append(f'<g><title>{NAMES[s]}, long test: {b:.1f}%</title><circle cx="{x(b):.1f}" cy="{y}" r="7" class="s-v2 ring">'
                   f'<animate attributeName="cx" from="{x(a):.1f}" to="{x(b):.1f}" dur="1.1s" begin="indefinite" fill="freeze"/></circle></g>')
        out.append(f'<text x="{x(a) + 12:.1f}" y="{y + 5}" class="val">{a:.0f}%</text>')
        out.append(f'<text x="{x(b) - 12:.1f}" y="{y + 5}" class="val" text-anchor="end">{b:.0f}%'
                   f'<animate attributeName="opacity" from="0" to="1" dur=".4s" begin="indefinite" fill="freeze"/></text>')
    out.append("</svg>")
    return "\n".join(out)

def tokens():
    W, left, right, top, row = 680, 210, 90, 10, 40
    H = top + row * len(ORDER) + 30
    vals = {s: int(v2rows[s]["avg_prompt_tokens"]) for s in ORDER}
    mx = 22000
    x = lambda v: (v / mx) * (W - left - right)
    out = [f'<svg class="viz" viewBox="0 0 {W} {H}" role="img" aria-labelledby="f2t f2d" width="100%">',
           '<title id="f2t">Average prompt tokens per question, long test</title>',
           '<desc id="f2d">' + "; ".join(f"{NAMES[s]}: {vals[s]:,} tokens" for s in ORDER) + '</desc>']
    for t in range(0, mx + 1, 5000):
        out.append(f'<line x1="{left + x(t):.1f}" x2="{left + x(t):.1f}" y1="{top}" y2="{H - 26}" class="grid"/>'
                   f'<text x="{left + x(t):.1f}" y="{H - 8}" class="tick" text-anchor="middle">{t // 1000}K</text>')
    for i, s in enumerate(ORDER):
        y = top + row * i + 8
        w = max(4, x(vals[s]))
        out.append(f'<text x="{left - 14}" y="{y + 17}" class="lab" text-anchor="end">{NAMES[s]}</text>')
        out.append(f'<g><title>{NAMES[s]}: {vals[s]:,} prompt tokens per question</title>'
                   f'<path d="M{left},{y} h{w - 4:.1f} a4,4 0 0 1 4,4 v16 a4,4 0 0 1 -4,4 h-{w - 4:.1f} z" class="s-v2"/></g>')
        out.append(f'<text x="{left + w + 8:.1f}" y="{y + 17}" class="val">{vals[s]:,}</text>')
    out.append("</svg>")
    return "\n".join(out)

def matrix():
    qs = json.load(open(ROOT / "v2/questions.json"))
    c = collections.defaultdict(int)
    for r in csv.DictReader(open(ROOT / "v2/scored_answers.csv")):
        c[(r["system"], r["id"])] += int(r["correct"])
    head = "<tr><th>#</th><th>Type</th><th>Question</th><th>Expected</th>" + "".join(
        f"<th>{n}</th>" for n in ["SM", "Mem0", "A", "B"]) + "</tr>"
    rows = []
    for q in qs:
        cells = "".join(f'<td class="m{c[(s, q["id"])]}">{c[(s, q["id"])]}/3</td>' for s in ORDER)
        rows.append(f'<tr><td>{q["id"]}</td><td>{q["type"]}</td><td>{escape(q["question"])}</td>'
                    f'<td>{escape(q["answer"])}</td>{cells}</tr>')
    return f'<table class="mx"><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table>'

page = (Path(__file__).parent / "template.html").read_text()
page = page.replace("{{FIG1}}", dumbbell()).replace("{{FIG2}}", tokens()).replace("{{MATRIX}}", matrix())
for slot, draw in diagrams.ALL.items():
    assert page.count(slot) == 1, slot
    page = page.replace(slot, draw())
_n = iter(range(1, 100))
page = re.sub(r"Figure #\.", lambda m: f"Figure {next(_n)}.", page)
assert "{{" not in page
SITE.write_text(page)
print("wrote", SITE)
