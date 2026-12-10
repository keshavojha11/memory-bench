# HOW THIS WORKS
# 1. For each of the 4 systems: ingest the chat (vendors skip this if already ingested), then ask all 30 questions.
# 2. For each question: time the retrieval, then call the shared answer() step (same prompt + model for all).
# 3. Saves one line per (system, question) to answers.jsonl: retrieved text, raw answer, expected answer,
#    retrieval and answer seconds, prompt tokens, answer cost. NO scoring here: score.py does that later.
# 4. Run all systems:  python run.py      or just one:  python run.py baseline_a
import sys; sys.path.insert(0, "..")  # shared code (common.py, systems.py) lives in the repo root
import json, sys, time
from common import load_chat, load_questions, answer
from systems import SYSTEMS

OUT = "answers.jsonl"

def main():
    names = sys.argv[1:] or list(SYSTEMS)
    chat, questions = load_chat(), load_questions()
    with open(OUT, "w") as out:
        for name in names:
            system = SYSTEMS[name]()
            system.ingest(chat)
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
                print(f"{name:12} {q['id']}  {result['answer'][:40]!r:44} expected {q['answer']}")

if __name__ == "__main__":
    main()
