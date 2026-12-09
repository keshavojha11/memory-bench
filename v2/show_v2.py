# HOW THIS WORKS (v2, made for screen recording)
# 1. Replays SAVED answers for one question: it asks no system, costs nothing, and matches the scores exactly.
#    Usage (from v2/):  python3 show_v2.py Q23            all four systems
#                       python3 show_v2.py Q22 mem0       one system only
# 2. Shows run 1 (all 3 runs gave the same verdict for the questions in the video).
# 3. For each system: RIGHT/WRONG from scored_answers.csv, the answer, and the first few memories it retrieved.
import csv, json, sys, textwrap

qid = sys.argv[1].upper()
systems = sys.argv[2:] or ["baseline_a", "baseline_b", "mem0", "supermemory"]
NAMES = {"baseline_a": "Baseline A (my vector search)", "baseline_b": "Baseline B (whole chat in prompt)",
         "mem0": "Mem0", "supermemory": "Supermemory"}
SHOW = 4  # memories per system, so it fits on screen

marks = {(r["system"], r["id"]): r["correct"] for r in csv.DictReader(open("scored_answers.csv")) if r["run"] == "1"}
for s in systems:
    r = next(r for r in map(json.loads, open(f"answers_{s}.jsonl")) if r["id"] == qid and r["run"] == 1)
    if s == systems[0]:
        print(f"\nQUESTION: {r['question']}     (correct: {r['expected']})\n")
    mark = "RIGHT" if marks[(s, qid)] == "1" else "WRONG"
    print(f"{NAMES[s]:<36} {mark:<6} answer: {r['answer'] or '(blank)'}")
    if s == "baseline_b":
        print(f"    sent the model all {r['n_retrieved']} messages ({r['prompt_tokens']:,} tokens)\n")
        continue
    for m in r["retrieved"][:SHOW]:
        print(textwrap.shorten(f"    - {m}", width=90, placeholder=" ..."))
    print()
