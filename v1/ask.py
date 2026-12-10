# HOW THIS WORKS
# 1. Ask any question you like to all 4 systems, side by side:   python ask.py "Where does Andy live?"
#    Or only some systems:   python ask.py "Where does Andy live?" mem0 supermemory
# 2. For each system it shows what was retrieved (first 5 items) and the final answer.
# 3. Same retrieve() + same answer() as the real run, so what you see is exactly what the run does.
# 4. It saves nothing; it's for exploring (and for the side-by-side video demo in P7).
import sys; sys.path.insert(0, "..")  # shared code (common.py, systems.py) lives in the repo root
import sys
from common import load_chat, answer
from systems import SYSTEMS

question = sys.argv[1]
names = sys.argv[2:] or list(SYSTEMS)
chat = load_chat()

for name in names:
    system = SYSTEMS[name]()
    system.ingest(chat)
    memories = system.retrieve(question)
    result = answer(question, memories)
    print(f"\n=== {name} ===  ({len(memories)} retrieved, {result['prompt_tokens']} prompt tokens)")
    for m in memories[:5]:
        print(f"   {m[:110]}")
    if len(memories) > 5:
        print(f"   ... and {len(memories) - 5} more")
    print(f" ANSWER: {result['answer']}")
