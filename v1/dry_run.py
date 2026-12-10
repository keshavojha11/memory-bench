# HOW THIS WORKS
# 1. Picks one system by name from the command line, e.g.  python dry_run.py baseline_a
# 2. Feeds it the whole chat (ingest), then asks only 3 test questions:
#    Q11 (update), Q19 (multi-hop), Q28 (never-said).
# 3. For each question prints what was retrieved, the answer, and the expected answer.
# 4. It saves nothing: it only proves the pipeline works before the real run.
import sys; sys.path.insert(0, "..")  # shared code (common.py, systems.py) lives in the repo root
import sys
from common import load_chat, load_questions, answer
from systems import SYSTEMS

DRY_IDS = ["Q11", "Q19", "Q28"]

system = SYSTEMS[sys.argv[1]]()
system.ingest(load_chat())
for q in [q for q in load_questions() if q["id"] in DRY_IDS]:
    memories = system.retrieve(q["question"])
    result = answer(q["question"], memories)
    print(f"\n{q['id']} ({q['type']}): {q['question']}")
    for m in memories[:10]:
        print(f"   retrieved: {m}")
    if len(memories) > 10:
        print(f"   ... ({len(memories)} retrieved in total)")
    print(f" -> answer: {result['answer']!r}   expected: {q['answer']}   "
          f"[{result['prompt_tokens']} prompt tokens, {result['answer_seconds']}s, via {result['provider']}]")
