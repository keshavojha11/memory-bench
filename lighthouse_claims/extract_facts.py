# HOW THIS WORKS
# Turns the v2 chat (90 days, 1,000 messages) into short standalone memories, the way an agent following
# Lighthouse's docs would save them ("understandable without conversation context"), one memory per fact.
# 1. One call per day to the SAME model that answers every benchmark question (gpt-oss-20b via common.py),
#    temperature 0, with a generic memory-agent prompt: no knowledge of the questions or the planted facts.
# 2. Each fact is written as a dated, standalone sentence about Andy (the user) or a person he mentions.
#    Requests to the assistant (recommendations, reminders, tips) are skipped, as a memory agent would.
# 3. Output: facts.jsonl (day, date, fact). Saved ONCE and reused by every test, so all runs store identical
#    memories. Resumable: days already in facts.jsonl are skipped.
# Usage (from lighthouse_claims/):  ../.venv/bin/python extract_facts.py
import json, os, sys
from itertools import groupby
sys.path.insert(0, "..")
os.environ.setdefault("MAX_TOKENS", "6000")  # extraction needs room for the model's hidden reasoning
from common import call_model

CHAT = "../v2/chat.jsonl"
OUT = "facts.jsonl"

PROMPT = """You are the memory agent of a personal AI assistant. The user's name is Andy.
Below are the messages Andy sent to the assistant on {date}.

Save what is worth remembering long term: facts about Andy's life (pets, home, job, routines, preferences,
plans, appointments, changes) and facts about people he mentions. Skip requests to the assistant
(recommendations, reminders, tips, questions) unless they reveal a fact about Andy.

Write each memory as ONE short standalone sentence that makes sense without this conversation: name the
person ("Andy", not "I"), and start with the date in brackets, e.g. "[{date}] Andy's dog is called Luke."
If nothing is worth saving, return an empty list.

Reply with a JSON array of strings and nothing else.

Messages:
{messages}"""


def parse(text):
    text = text.strip()
    start, end = text.find("["), text.rfind("]")
    facts = json.loads(text[start:end + 1]) if start != -1 and end > start else None
    if not isinstance(facts, list) or not all(isinstance(f, str) for f in facts):
        raise ValueError(f"not a JSON list of strings: {text[:200]!r}")
    return [f.strip() for f in facts if f.strip()]


def main():
    chat = [json.loads(l) for l in open(CHAT)]
    done = {json.loads(l)["day"] for l in open(OUT)} if os.path.exists(OUT) else set()
    with open(OUT, "a") as out:
        for day, msgs in groupby(chat, key=lambda m: m["day"]):
            if day in done:
                continue
            msgs = list(msgs)
            date = msgs[0]["timestamp"][:10]
            prompt = PROMPT.format(date=date, messages="\n".join(f"- {m['content']}" for m in msgs))
            for attempt in range(3):  # a malformed reply is a model glitch: ask again
                r, _ = call_model(prompt)
                try:
                    facts = parse(r.choices[0].message.content or "")
                    break
                except (ValueError, json.JSONDecodeError) as e:
                    print(f"  day {day}: retry ({e})", flush=True)
            else:
                raise RuntimeError(f"day {day}: no valid fact list after 3 tries")
            for f in facts:
                out.write(json.dumps({"day": day, "date": date, "fact": f}) + "\n")
            out.flush()
            print(f"day {day:2} {date}: {len(facts)} facts", flush=True)


if __name__ == "__main__":
    main()
