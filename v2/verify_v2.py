# HOW THIS WORKS (v2)
# 1. Reads v2/chat.jsonl and v2/answer_key.csv. It checks; it never changes anything.
# 2. Check A: every planted line appears exactly once, word for word, on its planned day.
# 3. Check B: never-said facts have no message at all.
# 4. Check C: every noise line passes the same rule check used when generating (easy or hard rules).
# 5. Prints counts and PASS/FAIL; exits with an error if anything fails.
import csv, json, sys
from collections import Counter
from generate_chat_v2 import is_clean, KEY_FILE, CHAT_FILE

chat = [json.loads(l) for l in open(CHAT_FILE)]
key = list(csv.DictReader(open(KEY_FILE)))
problems = []
for row in key:
    if row["day"]:
        hits = [m for m in chat if m["content"] == row["planted_text"]]
        if len(hits) != 1:
            problems.append(f"{row['id']}: found {len(hits)} times, expected 1")
        elif hits[0]["day"] != int(row["day"]):
            problems.append(f"{row['id']}: on day {hits[0]['day']}, expected {row['day']}")
    elif any(m["planted_id"] == row["id"] for m in chat):
        problems.append(f"{row['id']}: never-said fact has a message")
for m in chat:
    if m["kind"] != "planted" and not is_clean(m["content"], m["kind"]):
        problems.append(f"leak in message {m['id']} (day {m['day']}): {m['content']}")

per_day = Counter(m["day"] for m in chat)
print(f"{len(chat)} messages over {len(per_day)} days ({min(per_day.values())}-{max(per_day.values())} per day); "
      f"kinds: {dict(Counter(m['kind'] for m in chat))}")
if problems:
    print("FAIL"); print("\n".join(problems)); sys.exit(1)
print("PASS: all planted facts exact and on the right day, no rule-check leaks")
