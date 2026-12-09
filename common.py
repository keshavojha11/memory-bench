# HOW THIS WORKS
# 1. Shared settings and helpers used by every other script, so they can't drift apart.
# 2. One OpenRouter client (OpenAI-compatible); ANSWER_MODEL answers for all systems, EMBED_MODEL is for Baseline A.
# 3. PROVIDER pins one provider with no fallbacks, so every answer comes from the same "kitchen".
# 4. dated() writes the date into each message's text, so all systems get identical input.
# 5. answer() is THE shared step: same prompt + same model for every system; records tokens, cost, time,
#    retries (max 2) if the model returns an empty reply, and waits + retries on "429 too many requests"
#    or dropped connections. None of these are memory results, so they never count against a system.
# 6. BENCH_ID and TODAY come from the environment so v2/ can reuse this code; defaults are exactly v1's settings.
import csv, json, os, time
import openai
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(Path(__file__).parent / ".env")  # keys live next to this file

router = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"])

ANSWER_MODEL = "openai/gpt-oss-20b"
EMBED_MODEL = "openai/text-embedding-3-small"
PROVIDER = {"order": ["deepinfra"], "allow_fallbacks": False}
BENCH_ID = os.environ.get("BENCH_ID", "andy-bench-v1")  # vendor user id / namespace
TODAY = os.environ.get("TODAY", "2026-07-01")  # the "as of" date questions are asked on
MAX_TOKENS = int(os.environ.get("MAX_TOKENS", "2000"))  # answer budget incl. hidden reasoning; v1 used 2000
TOP_K = 10  # both vendors' default search limit is 10, so every retrieval system gets 10 items

CHAT_FILE = "chat.jsonl"
KEY_FILE = "answer_key.csv"
QUESTIONS_FILE = "questions.json"

PROMPT = """You answer questions about a user named Andy, using ONLY the memories below.
Today is {today}. If memories conflict, trust the most recent one.
Answer in a few words. If the memories do not contain the answer, reply exactly: unknown

Memories:
{memories}

Question: {question}
Answer:"""


def load_chat():
    return [json.loads(line) for line in open(CHAT_FILE)]

def load_questions():
    return json.load(open(QUESTIONS_FILE))

def dated(msg):
    return f"[{msg['timestamp'][:10]}] {msg['content']}"

def call_model(prompt):
    # "429 Too Many Requests" or a dropped connection says nothing about memory: wait and try again.
    for wait in [10, 20, 40, 60, 120, 120, 180, 300, 300]:  # ~19 min of patience in total
        try:
            start = time.time()
            r = router.chat.completions.create(
                model=ANSWER_MODEL, messages=[{"role": "user", "content": prompt}],
                max_tokens=MAX_TOKENS, temperature=0, extra_body={"provider": PROVIDER},
            )
            return r, time.time() - start  # time only the successful call, so waiting doesn't count as latency
        except (openai.RateLimitError, openai.APIConnectionError, openai.InternalServerError) as e:
            print(f"    model call failed ({type(e).__name__}), waiting {wait}s", flush=True)
            time.sleep(wait)
    raise RuntimeError("answering model unavailable after repeated retries")

def answer(question, memories):
    prompt = PROMPT.format(today=TODAY, memories="\n".join(f"- {m}" for m in memories) or "(none)", question=question)
    for attempt in range(3):  # an empty reply is a model glitch, not a memory result: retry up to 2 times
        r, seconds = call_model(prompt)
        text = (r.choices[0].message.content or "").strip()
        if text:
            break
    return {
        "answer": text,
        "empty_retries": attempt,
        "finish_reason": r.choices[0].finish_reason,
        "answer_seconds": round(seconds, 2),
        "prompt_tokens": r.usage.prompt_tokens,
        "answer_cost_usd": getattr(r.usage, "cost", None),
        "provider": getattr(r, "provider", None),
    }
