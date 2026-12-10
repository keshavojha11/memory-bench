# HOW THIS WORKS
# 1. Shows one question from the real run, for every system:   python show.py Q07
# 2. For each system prints: the answer, right/wrong (from scored_answers.csv), and everything it retrieved.
# 3. Reads only saved files (answers.jsonl, scored_answers.csv): it asks no system and costs nothing.
# 4. Use it in P6 to decide if a wrong answer is a retrieval failure, a reasoning failure, or a scoring bug.
import sys; sys.path.insert(0, "..")  # shared code (common.py, systems.py) lives in the repo root
import csv, json, sys

qid = sys.argv[1].upper()
marks = {(r["system"], r["id"]): r["correct"] for r in csv.DictReader(open("scored_answers.csv"))}
for r in map(json.loads, open("answers.jsonl")):
    if r["id"] != qid:
        continue
    mark = "RIGHT" if marks[(r["system"], qid)] == "1" else "WRONG"
    print(f"\n=== {r['system']} === {mark}   answer: {r['answer']!r}   expected: {r['expected']}")
    print(f"    question: {r['question']}")
    for m in r["retrieved"][:15]:
        print(f"    retrieved: {m[:120]}")
    if len(r["retrieved"]) > 15:
        print(f"    ... {len(r['retrieved']) - 15} more (Baseline B sees the whole chat)")
