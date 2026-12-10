# HOW THIS WORKS
# 1. Turns 4 fake "chat messages" and 2 questions into vectors (1,536 numbers each).
# 2. Prints the first 8 numbers of one vector so you can see what a vector looks like.
# 3. For each question, scores every message by "similarity" (1.0 = same meaning, ~0 = unrelated).
# 4. Prints the messages ranked best-first. This ranking IS vector search, a tiny Baseline A.
import os, math
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
router = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"])

messages = [
    "I just moved to Berlin last week",
    "My dog Momo hates the rain",
    "meeting my dad onfriday",
    "Work was stressful, big deadline on Friday",
]
questions = ["Where do I live?", "what is on friday?"]

def embed(texts):
    r = router.embeddings.create(model="openai/text-embedding-3-small", input=texts)
    return [d.embedding for d in r.data]

def similarity(a, b):
    # cosine similarity: do the two arrows point the same way?
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))

msg_vecs = embed(messages)
q_vecs = embed(questions)

print(f'First 8 of 1,536 numbers for "{messages[0]}":')
print([round(x, 4) for x in msg_vecs[0][:8]], "...\n")

for q, qv in zip(questions, q_vecs):
    print(f'Question: "{q}"')
    ranked = sorted(zip(messages, msg_vecs), key=lambda m: similarity(qv, m[1]), reverse=True)
    for msg, mv in ranked:
        print(f"  {similarity(qv, mv):.3f}  {msg}")
    print()
