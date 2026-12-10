# HOW THIS WORKS
# Same loop as run.py (v1 short test: 30 questions, 1 run) for systems added later, but each system writes its
# own answers_<system>_v1.jsonl, so the original answers.jsonl is never overwritten.
# Usage:  .venv/bin/python run_v1_extra.py lighthouse lighthouse_k10
import sys; sys.path.insert(0, "..")  # shared code (common.py, systems.py) lives in the repo root
import json, sys, time
from common import load_chat, load_questions, answer
from systems import SYSTEMS

chat, questions = load_chat(), load_questions()
for name in sys.argv[1:]:
    system = SYSTEMS[name]()
    system.ingest(chat)
    with open(f"answers_{name}_v1.jsonl", "w") as out:
        for q in questions:
            start = time.time()
            memories = system.retrieve(q["question"])
            retrieval_seconds = round(time.time() - start, 2)
            result = answer(q["question"], memories)
            row = {"system": name, "id": q["id"], "type": q["type"], "question": q["question"],
                   "expected": q["answer"], "retrieved": memories, "n_retrieved": len(memories),
                   "retrieval_seconds": retrieval_seconds, **result}
            out.write(json.dumps(row) + "\n")
            out.flush()
            print(f"{name:15} {q['id']}  {result['answer'][:40]!r:44} expected {q['answer']}", flush=True)
