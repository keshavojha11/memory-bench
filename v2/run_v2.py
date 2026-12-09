# HOW THIS WORKS (v2)
# 1. Runs ONE system on all 60 questions, 3 times (runs), so we can see how much scores wobble between runs.
#    Usage (from v2/):  BENCH_ID=andy-bench-v2 TODAY=2026-08-30 MAX_TOKENS=8000 ../.venv/bin/python run_v2.py mem0
# 2. Ingests first (vendors only once: a marker in v2/state/ prevents storing the chat twice).
# 3. Same retrieve() + shared answer() as v1. Saves raw rows to answers_<system>.jsonl with a "run" field.
# 4. One file per system, so systems can run in parallel without writing over each other.
# 5. RESUMES: answers already saved are kept and skipped, so a crash (e.g. provider "429") loses nothing.
import json, os, sys, time
sys.path.insert(0, "..")
assert (os.environ.get("BENCH_ID"), os.environ.get("TODAY"), os.environ.get("MAX_TOKENS")) == ("andy-bench-v2", "2026-08-30", "8000"), "set BENCH_ID, TODAY, MAX_TOKENS"
from common import load_chat, load_questions, answer
from systems import SYSTEMS

RUNS = 3
name = sys.argv[1]
system = SYSTEMS[name]()
system.ingest(load_chat())
questions = load_questions()
path = f"answers_{name}.jsonl"
done = {(r["run"], r["id"]) for r in map(json.loads, open(path))} if os.path.exists(path) else set()
with open(path, "a") as out:
    for run in range(1, RUNS + 1):
        for q in questions:
            if (run, q["id"]) in done:
                continue
            start = time.time()
            memories = system.retrieve(q["question"])
            retrieval_seconds = round(time.time() - start, 2)
            result = answer(q["question"], memories)
            out.write(json.dumps({"system": name, "run": run, "id": q["id"], "type": q["type"],
                                  "question": q["question"], "expected": q["answer"], "retrieved": memories,
                                  "n_retrieved": len(memories), "retrieval_seconds": retrieval_seconds, **result}) + "\n")
            out.flush()
        print(f"{name}: run {run}/{RUNS} done", flush=True)
