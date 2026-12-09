# HOW THIS WORKS
# 1. Loads the three API keys from .env (never prints them).
# 2. OpenRouter: asks the answering model to say "ok", and embeds one short sentence.
# 3. Mem0 and Supermemory: runs one search for a user who has no memories yet.
# 4. Each check prints PASS or FAIL with the error, so you can see which key is wrong.
import os
from dotenv import load_dotenv
from openai import OpenAI
from mem0 import MemoryClient
from supermemory import Supermemory

load_dotenv()

def check(name, fn):
    try:
        print(f"PASS {name}: {fn()}")
    except Exception as e:
        print(f"FAIL {name}: {type(e).__name__}: {e}")

router = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"])

def chat():
    r = router.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[{"role": "user", "content": "Reply with the single word: ok"}],
        max_tokens=200,
    )
    return f"model said {r.choices[0].message.content!r}, served by {getattr(r, 'provider', '?')}"

def embed():
    r = router.embeddings.create(model="openai/text-embedding-3-small", input="hello")
    return f"vector of {len(r.data[0].embedding)} numbers"

def mem0():
    r = MemoryClient(api_key=os.environ["MEM0_API_KEY"]).search("test", filters={"user_id": "keycheck"})
    return f"search returned {r}"

def supermemory():
    r = Supermemory(api_key=os.environ["SUPERMEMORY_API_KEY"]).search("keycheck", query="test", limit=1)
    return f"search returned {len(r.results)} results"

for name, fn in [("OpenRouter chat", chat), ("OpenRouter embeddings", embed), ("Mem0", mem0), ("Supermemory", supermemory)]:
    check(name, fn)
