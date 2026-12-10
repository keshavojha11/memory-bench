# HOW THIS WORKS
# Builds scorecard.md ONLY from the saved result files, so every number traces back to a file:
#   results/t1_summary.json (Test 1 + Test 4, made by the scoring step), results/t2_restore.json,
#   results/t3_forget.json, ../v2/answers_lighthouse*.jsonl (one memory per day), ../v2/results.csv (others).
# Docs quotes are copied from docs.lighthouse.storage (memory/intro, memory/mcp/tools-common), read 2026-12-10.
# Usage (from lighthouse_claims/):  ../.venv/bin/python scorecard.py
import csv, json, sys, collections
sys.path.insert(0, "..")
from score import is_correct

qs = {q["id"]: q for q in json.load(open("../v2/questions.json"))}
t1 = json.load(open("results/t1_summary.json"))
t2 = json.load(open("results/t2_restore.json"))
t3 = json.load(open("results/t3_forget.json"))
others = {r["system"]: float(r["mean_score"]) for r in csv.DictReader(open("../v2/results.csv"))}

def mean_score(path):
    runs = collections.Counter()
    for r in map(json.loads, open(path)):
        runs[r["run"]] += int(is_correct(r["answer"], qs[r["id"]]))
    return round(sum(runs.values()) / len(runs), 1), ", ".join(str(v) for _, v in sorted(runs.items()))

day5, day5_runs = mean_score("../v2/answers_lighthouse.jsonl")
day10, day10_runs = mean_score("../v2/answers_lighthouse_k10.jsonl")
k5, k10, k20 = t1["k5"], t1["k10"], t1["k20"]
B, C = t2["machineB"], t2["machineC"]
n = len(t3["targets"])
count = lambda xs: sum(1 for x in xs if x is True)

lines = f"""# Lighthouse Memory: claims scorecard

SDK @lighthouse-ai/* 0.4.1, BatchedEngine, embedder local:Xenova/all-MiniLM-L6-v2, local-fs storage.
Dataset: v2 (90 days, 1,000 messages, 60 questions, 3 runs). Answering model and scoring shared with every system.

| # | Claim (docs.lighthouse.storage) | Result | Verdict |
|---|---|---|---|
| 1 | "Recall by meaning"; a memory should be "understandable without conversation context" | One memory per message: **{k5['mean']}/60** (runs {', '.join(str(v) for v in k5['runs'].values())}); one memory per day: {day5}/60 (runs {day5_runs}). Mem0 {others['mem0']}, Supermemory {others['supermemory']}, baselines {others['baseline_a']} / {others['baseline_b']} | PASS when used as documented |
| 2 | Store "can be restored on a brand-new machine from just a snapshot CID" | Snapshot CID: {B['memories_restored']}/{t2['machineA_memories']} memories in {B['seconds']} s, same 5 results for {B['identical_recall_set']} questions (exact order {B['identical_recall_order']}). From batches only: {C['memories_restored']}/{t2['machineA_memories']} in {C['seconds']} s, {C['identical_recall_set']} | {t2['verdict']} (local folder, not network) |
| 3 | Forget: "only edits the index - no tombstone ... comes back on memory_rebuild_index, and remains in any earlier memory_snapshot_index CID" | {n} memories forgotten: removed from search {n - count(t3['after_forget_recalled'])}/{n}; still in stored batches {count(t3['still_in_network_blobs'])}/{n}; back after rebuild {count(t3['back_after_rebuild_from_blobs'])}/{n}; back after older snapshot {count(t3['back_after_restore_from_old_snapshot'])}/{n} | WORKS AS DOCUMENTED (privacy gap) |
| 4 | Default recall limit 5 | 5: {k5['mean']} · 10: {k10['mean']} · 20: {k20['mean']} (/60). Prompt tokens {k5['avg_prompt_tokens']} / {k10['avg_prompt_tokens']} / {k20['avg_prompt_tokens']} | PASS (10 slightly better) |

## Test 1 detail (one memory per message)
| Limit | Total /60 | Stable /15 | Changing /16 | Multi-hop /10 | Dates /10 | Never said /9 | Search misses | Cost (180 answers) |
|---|---|---|---|---|---|---|---|---|
""" + "\n".join(
    f"| {k} | {s['mean']} | {s['by_type']['stable']} | {s['by_type']['update+reversal']} | {s['by_type']['multi-hop']} | "
    f"{s['by_type']['time-bound']} | {s['by_type']['never-said']} | {s['search_missed']} of {s['wrong_excl_never_said']} | ${s['cost_usd']} |"
    for k, s in (("5", k5), ("10", k10), ("20", k20))) + f"""

One memory per day, for comparison: 5 results {day5}/60 (runs {day5_runs}), 10 results {day10}/60 (runs {day10_runs}).

## Hosted service bug (not scored)
Memory dashboard "Flush to Lighthouse" -> HTTP 403 "Trial expired. Your trial period has expired. Please upgrade to a
paid plan", while the connected Storage account shows "You have 14 days left in your 14-day free trial" (2026-12-10).
"""
open("scorecard.md", "w").write(lines)
print(lines)
