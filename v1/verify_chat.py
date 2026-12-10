# HOW THIS WORKS
# 1. Reads chat.jsonl and answer_key.csv. It checks; it never changes anything.
# 2. Check A: every planted line appears exactly once, word for word, on its planned day.
# 3. Check B: never-said facts have no message at all.
# 4. Check C: no noise message contains a banned word or a number (no leaks).
# 5. Prints PASS/FAIL for each check and exits with an error if anything fails.
import sys; sys.path.insert(0, "..")  # shared code (common.py, systems.py) lives in the repo root
import csv, json, sys
from collections import Counter
from common import CHAT_FILE, KEY_FILE
from generate_chat import is_clean

chat = [json.loads(l) for l in open(CHAT_FILE)]
key = list(csv.DictReader(open(KEY_FILE)))
problems = []

# Check A: planted lines exact, once, right day
for row in key:
    if not row["day"]:
        continue
    hits = [m for m in chat if m["content"] == row["planted_text"]]
    if len(hits) != 1:
        problems.append(f"{row['id']}: found {len(hits)} times, expected 1")
    elif hits[0]["day"] != int(row["day"]):
        problems.append(f"{row['id']}: on day {hits[0]['day']}, expected day {row['day']}")

# Check B: never-said facts never planted
for row in key:
    if row["type"] == "never-said" and any(m["planted_id"] == row["id"] for m in chat):
        problems.append(f"{row['id']}: never-said fact has a message")

# Check C: noise is clean
for m in chat:
    if m["planted_id"] is None and not is_clean(m["content"]):
        problems.append(f"leak in message {m['id']} (day {m['day']}): {m['content']}")

per_day = Counter(m["day"] for m in chat)
print(f"{len(chat)} messages, days {min(per_day)}-{max(per_day)}, {min(per_day.values())}-{max(per_day.values())} per day")
print(f"planted: {sum(1 for m in chat if m['planted_id'])}, noise: {sum(1 for m in chat if not m['planted_id'])}")
if problems:
    print("FAIL"); print("\n".join(problems)); sys.exit(1)
print("PASS: all planted facts exact and on the right day, no leaks found")
