# HOW THIS WORKS
# Test 1 (+ Test 4). Claim: a memory should be "understandable without conversation context", and recall
# works "by meaning". We store ONE MEMORY PER MESSAGE: each of the 1,000 v2 chat messages, word for word, with
# its date (common.dated), so no AI rewriting can drop or invent facts. (An AI fact-extraction attempt was
# dropped: gpt-oss-20b lost some of Andy's facts, e.g. day 10 "Luke only eats chicken kibble";
# not used in any result and not published.)
# 1. Machine A stores every message as its own memory (remember), then flush(). Store:
#    work/machineA (index) + work/network (stands in for IPFS/Filecoin). Done once (marker file).
# 2. Asks the 60 v2 questions, 3 runs, with recall limit 5 (the default), 10 and 20 (Test 4), through the
#    same shared answer() step as every other system. Answers: results/answers_facts_k{5,10,20}.jsonl,
#    same row format as v2/answers_*.jsonl. Resumable.
# Usage (from lighthouse_claims/):  ../.venv/bin/python t1_messages.py
import json, os, sys, time
os.environ.update(BENCH_ID="andy-bench-v2", TODAY="2026-08-30", MAX_TOKENS="8000")
sys.path.insert(0, "..")
from common import answer, dated
from lh import Bridge

MARKER = "work/machineA.ingested"
RUNS = 3

def main():
    facts = [dated(json.loads(l)) for l in open("../v2/chat.jsonl")]
    questions = json.load(open("../v2/questions.json"))
    lh = Bridge("work/machineA", "work/network")
    if not os.path.exists(MARKER):
        assert lh.call(op="status")["memories"] == 0, "machineA is not empty"
        for f in facts:
            lh.call(op="remember", content=f)
        print("flush", lh.call(op="flush"), flush=True)
        st = lh.call(op="status")
        assert st["memories"] == len(facts) and st["pendingMemories"] == 0, st
        assert st["embeddings"].startswith("local:"), st
        open(MARKER, "w").write(json.dumps(st) + "\n")
        print(f"stored {len(facts)} facts, embeddings {st['embeddings']}", flush=True)
    for k in (5, 10, 20):
        path = f"results/answers_msg_k{k}.jsonl"
        done = {(r["run"], r["id"]) for r in map(json.loads, open(path))} if os.path.exists(path) else set()
        with open(path, "a") as out:
            for run in range(1, RUNS + 1):
                for q in questions:
                    if (run, q["id"]) in done:
                        continue
                    start = time.time()
                    mems = [m["content"] for m in lh.call(op="recall", query=q["question"], limit=k)]
                    rs = round(time.time() - start, 3)
                    row = {"system": f"lighthouse_msg_k{k}", "run": run, "id": q["id"], "type": q["type"],
                           "question": q["question"], "expected": q["answer"], "retrieved": mems,
                           "n_retrieved": len(mems), "retrieval_seconds": rs, **answer(q["question"], mems)}
                    out.write(json.dumps(row) + "\n")
                    out.flush()
                print(f"k={k}: run {run}/{RUNS} done", flush=True)
    lh.close()

if __name__ == "__main__":
    main()
