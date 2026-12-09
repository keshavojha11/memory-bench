# HOW THIS WORKS (v2)
# 1. Reads every answers_<system>.jsonl and v2/questions.json. Same keyword rule as v1 (imported from ../score.py),
#    including text normalisation, so v1 and v2 are scored identically. No AI judge.
# 2. Writes scored_answers.csv (every answer, every run) for review.
# 3. Writes results.csv: one row per system with the MEAN score over 3 runs, the lowest and highest run,
#    mean score per question type, average latency, average prompt tokens and answer cost per question.
import csv, glob, json, sys
from collections import defaultdict
sys.path.insert(0, "..")
from score import is_correct, has_word, type_bucket, TYPES

questions = {q["id"]: q for q in json.load(open("questions.json"))}
rows = [json.loads(l) for f in sorted(glob.glob("answers_*.jsonl")) for l in open(f)]
scored = []
for r in rows:
    q = questions[r["id"]]
    scored.append({"system": r["system"], "run": r["run"], "id": r["id"], "type": type_bucket(q["type"]),
                   "question": q["question"], "expected": q["answer"], "answer": r["answer"],
                   "correct": int(is_correct(r["answer"], q)),
                   "stale_flag": int(any(has_word(r["answer"], s) for s in q["stale"])),
                   "retrieval_seconds": r["retrieval_seconds"], "answer_seconds": r["answer_seconds"],
                   "prompt_tokens": r["prompt_tokens"], "answer_cost_usd": r["answer_cost_usd"] or 0})
with open("scored_answers.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=scored[0].keys()); w.writeheader(); w.writerows(scored)

by_system = defaultdict(list)
for s in scored:
    by_system[s["system"]].append(s)
type_totals = {t: sum(1 for q in questions.values() if type_bucket(q["type"]) == t) for t in TYPES}
with open("results.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["system", "mean_score", "min_run", "max_run", "out_of"] + [f"{t}_mean/{type_totals[t]}" for t in TYPES] +
               ["avg_retrieval_s", "avg_answer_s", "avg_prompt_tokens", "answer_cost_per_q_usd"])
    for name, items in sorted(by_system.items()):
        runs = sorted({i["run"] for i in items})
        per_run = [sum(i["correct"] for i in items if i["run"] == r) for r in runs]
        n = len(items)
        w.writerow([name, round(sum(per_run) / len(runs), 1), min(per_run), max(per_run), len(questions)] +
                   [round(sum(i["correct"] for i in items if i["type"] == t) / len(runs), 1) for t in TYPES] +
                   [round(sum(i["retrieval_seconds"] for i in items) / n, 2), round(sum(i["answer_seconds"] for i in items) / n, 2),
                    round(sum(i["prompt_tokens"] for i in items) / n), f"{sum(i['answer_cost_usd'] for i in items) / n:.6f}"])
print(open("results.csv").read())
