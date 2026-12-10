# HOW THIS WORKS
# Builds the Lighthouse Memory write-up page, in the same format as the first write-up (../build.py).
# 1. Recomputes every number from the raw result files (answer files, restore and forget results, v2/results.csv)
#    and asserts that each one matches the number written in the text (EXPECT). A wrong number stops the build.
# 2. Draws the score chart (same bar style as the first write-up) and the diagrams from lh_diagrams.py.
# 3. Takes the stylesheet, theme button and scripts from ../template.html, so both pages look the same.
# 4. Writes ~/keshavojha11.github.io/memory-bench/lighthouse/index.html (local only; publishing is a separate git push).
# Usage (from ~/memory-bench):  .venv/bin/python writeup/lighthouse/build.py
import csv, json, collections, re, statistics, sys
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(HERE))
from score import is_correct  # noqa: E402
import lh_diagrams as diagrams  # noqa: E402

SITE = Path.home() / "keshavojha11.github.io/memory-bench/lighthouse/index.html"
qs = {q["id"]: q for q in json.load(open(ROOT / "v2/questions.json"))}
chat = [json.loads(l) for l in open(ROOT / "v2/chat.jsonl")]
planted = collections.defaultdict(list)
for m in chat:
    if m.get("planted_id"):
        planted[m["planted_id"]].append(m["content"])

FILES = {"day5": ROOT / "v2/answers_lighthouse.jsonl", "day10": ROOT / "v2/answers_lighthouse_k10.jsonl",
         "msg5": ROOT / "lighthouse_claims/results/answers_msg_k5.jsonl",
         "msg10": ROOT / "lighthouse_claims/results/answers_msg_k10.jsonl",
         "msg20": ROOT / "lighthouse_claims/results/answers_msg_k20.jsonl"}


def stats(path):
    rows = [json.loads(l) for l in open(path)]
    assert len(rows) == 180, path
    runs, per_q, cat = collections.Counter(), collections.Counter(), collections.Counter()
    wrong = found = 0
    for r in rows:
        q = qs[r["id"]]; ok = is_correct(r["answer"], q)
        runs[r["run"]] += ok; per_q[r["id"]] += ok
        cat["update+reversal" if q["type"] in ("update", "reversal") else q["type"]] += ok
        if not ok and q.get("facts"):
            wrong += 1
            text = "\n".join(r["retrieved"])
            found += all(any(p in text for p in planted[f]) for f in q["facts"])
    return {"mean": round(sum(runs.values()) / 3, 1), "runs": [runs[k] for k in sorted(runs)], "per_q": per_q,
            "cat": {k: round(v / 3, 1) for k, v in cat.items()}, "wrong": wrong, "missed": wrong - found, "found": found,
            "cost": round(sum(r.get("answer_cost_usd") or 0 for r in rows), 4),
            "tokens": round(statistics.mean(r["prompt_tokens"] for r in rows)),
            "ret_ms": round(statistics.mean(r["retrieval_seconds"] for r in rows) * 1000)}


S = {k: stats(p) for k, p in FILES.items()}
others = {r["system"]: r for r in csv.DictReader(open(ROOT / "v2/results.csv"))}
t1 = json.load(open(ROOT / "lighthouse_claims/results/t1_summary.json"))
t2 = json.load(open(ROOT / "lighthouse_claims/results/t2_restore.json"))
t3 = json.load(open(ROOT / "lighthouse_claims/results/t3_forget.json"))
hosted = json.load(open(ROOT / "lighthouse_claims/results/hosted_status.json"))

# Cross-check against the saved summary written during the run.
for k in ("k5", "k10", "k20"):
    s = S["msg" + k[1:]]
    assert s["mean"] == t1[k]["mean"] and s["runs"] == [t1[k]["runs"][x] for x in sorted(t1[k]["runs"])], k
    assert s["missed"] == t1[k]["search_missed"] and s["cost"] == t1[k]["cost_usd"] and s["tokens"] == t1[k]["avg_prompt_tokens"], k

# Every number written in template.html. The build fails if any of them no longer matches the data.
q02 = [json.loads(l) for l in open(FILES["msg5"])]
q02 = [r for r in q02 if r["id"] == "Q02"]
EXPECT = {
    "day5 mean": (S["day5"]["mean"], 20.7), "day5 runs": (S["day5"]["runs"], [21, 20, 21]),
    "day10 mean": (S["day10"]["mean"], 22.3),
    "day5 missed": ((S["day5"]["missed"], S["day5"]["wrong"]), (110, 118)),
    "day10 missed": ((S["day10"]["missed"], S["day10"]["wrong"]), (94, 113)),
    "msg5 mean": (S["msg5"]["mean"], 43.3), "msg5 runs": (S["msg5"]["runs"], [44, 43, 43]),
    "msg10 mean": (S["msg10"]["mean"], 44.3), "msg20 mean": (S["msg20"]["mean"], 42.0),
    "msg5 missed": ((S["msg5"]["missed"], S["msg5"]["wrong"]), (45, 50)),
    "msg10 missed": ((S["msg10"]["missed"], S["msg10"]["wrong"]), (41, 47)),
    "msg20 missed": ((S["msg20"]["missed"], S["msg20"]["wrong"]), (35, 54)),
    "msg5 update": (S["msg5"]["cat"]["update+reversal"], 12.0), "day5 stable": (S["day5"]["cat"]["stable"], 1.3),
    "never-said all setups": ([S[k]["cat"]["never-said"] for k in S], [9.0] * 5),
    "cost": ((S["msg5"]["cost"], S["msg10"]["cost"], S["msg20"]["cost"]), (0.0041, 0.0059, 0.0092)),
    "tokens": ((S["msg5"]["tokens"], S["msg10"]["tokens"], S["msg20"]["tokens"]), (228, 334, 549)),
    "ret ms": (S["msg5"]["ret_ms"], 8),
    "others": (tuple(others[s]["mean_score"] for s in ("supermemory", "mem0", "baseline_a", "baseline_b")), ("47.0", "43.3", "39.3", "39.3")),
    "mem0 update": (others["mem0"]["update+reversal_mean/16"], "9.0"),
    "Q20 day": (S["day5"]["per_q"]["Q20"], 0), "Q20 msg": (S["msg5"]["per_q"]["Q20"], 3),
    "Q22 msg": (S["msg5"]["per_q"]["Q22"], 3), "Q02 msg": (S["msg5"]["per_q"]["Q02"], 0),
    "Q02 beagle 3rd": ([[i for i, t in enumerate(r["retrieved"]) if "Luke is a beagle" in t] for r in q02], [[2]] * 3),
    "restore": ((t2["machineB"]["memories_restored"], t2["machineB"]["seconds"], t2["machineB"]["identical_recall_set"],
                 t2["machineB"]["identical_recall_order"], t2["machineC"]["memories_restored"], t2["machineC"]["seconds"],
                 t2["machineC"]["identical_recall_set"]), (1000, 0.09, "60/60", "59/60", 1000, 0.18, "60/60")),
    "forget": ((sum(not x for x in t3["after_forget_in_index"]), sum(not x for x in t3["after_forget_recalled"]),
                sum(x.startswith("error") for x in t3["after_forget_get_by_id"]), sum(t3["still_in_network_blobs"]),
                sum(t3["back_after_rebuild_from_blobs"]), sum(t3["back_after_restore_from_old_snapshot"])), (5, 5, 5, 5, 5, 5)),
    "hosted": ((hosted["engine"], hosted["embeddings"], hosted["flushEvery"]), ("batched", "local:Xenova/all-MiniLM-L6-v2", 10)),
    "local": ((t2["machineB"]["status"]["engine"], t2["machineB"]["status"]["embeddings"], t2["machineB"]["status"]["storage"]),
              ("batched", "local:Xenova/all-MiniLM-L6-v2", "local-fs")),
    "batch files": (json.load(open(ROOT / "lighthouse_claims/results/batch_files.json"))["batch_files"], 100),
    "msg20 found": (S["msg20"]["found"], 19), "msg5 multi": (S["msg5"]["cat"]["multi-hop"], 3.0),
    "planted msgs": (sum(len(v) for v in planted.values()), 58),
    "max run spread": (max(max(S[k]["runs"]) - min(S[k]["runs"]) for k in S), 2),
    "api retrieval s": ((others["mem0"]["avg_retrieval_s"], others["baseline_a"]["avg_retrieval_s"]), ("0.49", "1.14")),
    "hosted failures": (open(ROOT / "lighthouse_claims/results/hosted_bug.md").read().count("Seen 4 times"), 1),
    "k20 extra noise share": (round(1 - sum(t in {f"[{m['timestamp'][:10]}] {m['content']}" for m in chat if m.get("planted_id")}
                                    for r in map(json.loads, open(FILES["msg20"])) for t in r["retrieved"][5:]) / 2700, 2), 0.68),
    "found more at 20": ((S["msg5"]["found"], S["msg20"]["found"]), (5, 19)),
    "Q20 day never retrieved": ([any("new manager is Olivia" in t for t in r["retrieved"]) for r in map(json.loads, open(FILES["day5"])) if r["id"] == "Q20"], [False] * 3),
    "day 3 Aug messages": (len([m for m in chat if m["day"] == 64]), 11),
    "chat": ((len(chat), len({m["day"] for m in chat}), len(qs)), (1000, 90, 60)),
}
bad = {k: v for k, v in EXPECT.items() if v[0] != v[1]}
assert not bad, f"numbers in the text no longer match the data: {bad}"

day64 = [m["content"] for m in chat if m["day"] == 64]
HI = next(i for i, t in enumerate(day64) if "new manager is Olivia" in t)

ROWS = [("Supermemory", float(others["supermemory"]["mean_score"]), False),
        ("Lighthouse, per message, 10 results", S["msg10"]["mean"], True),
        ("Lighthouse, per message, 5 (default)", S["msg5"]["mean"], True),
        ("Mem0", float(others["mem0"]["mean_score"]), False),
        ("Lighthouse, per message, 20 results", S["msg20"]["mean"], True),
        ("Baseline A (vector search)", float(others["baseline_a"]["mean_score"]), False),
        ("Baseline B (whole chat)", float(others["baseline_b"]["mean_score"]), False),
        ("Lighthouse, per day, 10 results", S["day10"]["mean"], True),
        ("Lighthouse, per day, 5 (default)", S["day5"]["mean"], True)]


def scores():
    W, left, right, top, row = 680, 250, 50, 34, 34
    H = top + row * len(ROWS) + 30
    x = lambda v: v / 60 * (W - left - right)
    out = [f'<svg class="viz" viewBox="0 0 {W} {H}" role="img" aria-labelledby="f1t f1d" width="100%">',
           '<title id="f1t">Score out of 60 on the long test, mean of 3 runs</title>',
           '<desc id="f1d">' + "; ".join(f"{n}: {v:.1f}" for n, v, _ in ROWS) + '</desc>',
           f'<rect x="{left}" y="6" width="12" height="12" rx="2" class="s-v2"/><text x="{left + 18}" y="16" class="lab">Lighthouse Memory</text>',
           f'<rect x="{left + 170}" y="6" width="12" height="12" rx="2" class="s-v1"/><text x="{left + 188}" y="16" class="lab">Other systems (first write-up)</text>']
    for t in range(0, 61, 10):
        out.append(f'<line x1="{left + x(t):.1f}" x2="{left + x(t):.1f}" y1="{top}" y2="{H - 26}" class="grid"/>'
                   f'<text x="{left + x(t):.1f}" y="{H - 8}" class="tick" text-anchor="middle">{t}</text>')
    for i, (n, v, lh) in enumerate(ROWS):
        y = top + row * i + 6
        w = x(v)
        out.append(f'<text x="{left - 14}" y="{y + 15}" class="lab" text-anchor="end">{escape(n)}</text>')
        out.append(f'<g><title>{escape(n)}: {v:.1f} / 60</title><path d="M{left},{y} h{w - 4:.1f} a4,4 0 0 1 4,4 v12 a4,4 0 0 1 -4,4 '
                   f'h-{w - 4:.1f} z" class="{"s-v2" if lh else "s-v1"}"/></g>')
        out.append(f'<text x="{left + w + 8:.1f}" y="{y + 15}" class="val">{v:.1f}</text>')
    out.append("</svg>")
    return "\n".join(out)


def results_table():
    rows = [("Supermemory", others["supermemory"], None), ("Lighthouse, per message, 10", None, "msg10"),
            ("Lighthouse, per message, 5 (default)", None, "msg5"), ("Mem0", others["mem0"], None),
            ("Lighthouse, per message, 20", None, "msg20"), ("Baseline A (vector search)", others["baseline_a"], None),
            ("Baseline B (whole chat)", others["baseline_b"], None), ("Lighthouse, per day, 5 (default)", None, "day5")]
    out = ['<table class="res"><thead><tr><th>System</th><th>Mean /60</th><th>Runs</th><th>Stable /15</th><th>Changing /16</th>'
           '<th>Multi-hop /10</th><th>Dates /10</th><th>Never-said /9</th></tr></thead><tbody>']
    for name, o, k in rows:
        if o:
            v = [o["mean_score"], f'{o["min_run"]}–{o["max_run"]}', o["stable_mean/15"], o["update+reversal_mean/16"],
                 o["multi-hop_mean/10"], o["time-bound_mean/10"], o["never-said_mean/9"]]
        else:
            s, c = S[k], S[k]["cat"]
            v = [f'{s["mean"]:.1f}', f'{min(s["runs"])}–{max(s["runs"])}'] + [f'{c[t]:.1f}' for t in
                 ("stable", "update+reversal", "multi-hop", "time-bound", "never-said")]
        v[-1] = str(int(float(v[-1])))
        cls = ' class="best"' if k == "msg5" else ""
        out.append(f"<tr><td{cls}>{escape(name)}</td>" + "".join(f"<td{cls if i == 0 else ''}>{x}</td>" for i, x in enumerate(v)) + "</tr>")
    return "".join(out) + "</tbody></table>"


def limit_table():
    out = ["<table><thead><tr><th>Results returned</th><th>Score /60</th><th>Search misses</th><th>Prompt tokens</th>"
           "<th>Cost, 180 answers</th></tr></thead><tbody>"]
    for k, lab in (("msg5", "5 (default)"), ("msg10", "10"), ("msg20", "20")):
        s = S[k]
        out.append(f'<tr><td>{lab}</td><td>{s["mean"]:.1f}</td><td>{s["missed"]} of {s["wrong"]}</td><td>{s["tokens"]}</td><td>${s["cost"]:.4f}</td></tr>')
    return "".join(out) + "</tbody></table>"


def matrix():
    cols = [("day5", "Day, 5"), ("msg5", "Msg, 5"), ("msg10", "Msg, 10"), ("msg20", "Msg, 20")]
    head = "<tr><th>#</th><th>Type</th><th>Question</th><th>Expected</th>" + "".join(f"<th>{n}</th>" for _, n in cols) + "</tr>"
    rows = []
    for qid, q in qs.items():
        cells = "".join(f'<td class="m{S[k]["per_q"][qid]}">{S[k]["per_q"][qid]}/3</td>' for k, _ in cols)
        rows.append(f'<tr><td>{qid}</td><td>{q["type"]}</td><td>{escape(q["question"])}</td><td>{escape(q["answer"])}</td>{cells}</tr>')
    return f'<table class="mx"><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table>'


base = (HERE.parent / "template.html").read_text()
head, tail = base[:base.index("<main>") + len("<main>")], base[base.index("</main>"):]
body = (HERE / "template.html").read_text()
title = re.search(r"<!--TITLE:(.*?)-->", body).group(1).strip()
desc = re.search(r"<!--DESC:(.*?)-->", body).group(1).strip()
head = re.sub(r"<title>.*?</title>", f"<title>{escape(title)}</title>", head, count=1)
head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + escape(desc), head, count=1)
body = re.sub(r"<!--(TITLE|DESC):.*?-->\n?", "", body)
slots = {"{{RESULTS_TABLE}}": results_table(), "{{LIMIT_TABLE}}": limit_table(), "{{FIG_SCORES}}": scores(), "{{MATRIX}}": matrix(), "{{D_MECH}}": diagrams.mechanism(),
         "{{D_GRAIN}}": diagrams.grain(S["day5"]["mean"], S["msg5"]["mean"], day64, HI),
         "{{D_RF}}": diagrams.restore_forget(t2["machineB"]["memories_restored"], t2["machineB"]["seconds"],
                                             t2["machineB"]["identical_recall_set"], len(t3["targets"]))}
for k, v in slots.items():
    assert body.count(k) == 1, k
    body = body.replace(k, v)
_n = iter(range(1, 100))
body = re.sub(r"Figure #\.", lambda m: f"Figure {next(_n)}.", body)
assert "{{" not in body
SITE.parent.mkdir(parents=True, exist_ok=True)
SITE.write_text(head + "\n" + body + tail)
print("checked", len(EXPECT), "numbers; wrote", SITE)
