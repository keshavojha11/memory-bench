# HOW THIS WORKS
# For every WRONG answer of the given systems: was the chat message that holds the answer (the planted fact
# the question needs) inside the text the system retrieved? "Missed" = search never returned it, so the
# answering model could not have known. Multi-fact questions count as found only if ALL facts were retrieved.
# Usage (from v2/):  python3 retrieval_check.py lighthouse lighthouse_k10
import json, sys
sys.path.insert(0, "..")
from score import is_correct

questions = {q["id"]: q for q in json.load(open("questions.json"))}
planted = {}
for m in map(json.loads, open("chat.jsonl")):
    if m.get("planted_id"):
        planted.setdefault(m["planted_id"], []).append(m["content"])

for name in sys.argv[1:]:
    rows = [json.loads(l) for l in open(f"answers_{name}.jsonl")]
    wrong = found = 0
    for r in rows:
        q = questions[r["id"]]
        if is_correct(r["answer"], q) or not q.get("facts"):
            continue
        wrong += 1
        text = "\n".join(r["retrieved"])
        if all(any(c in text for c in planted.get(f, [])) for f in q["facts"]):
            found += 1
    print(f"{name}: {wrong} wrong answers (excluding never-said); needed message retrieved in {found}, "
          f"missed in {wrong - found}")
