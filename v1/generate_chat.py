# HOW THIS WORKS
# 1. Asks the LLM, in 5 batches, for ~175 boring "noise" messages with strict rules: no names, places, numbers.
# 2. Throws away any noise line containing a banned word (see BANNED), so no unplanned facts leak in.
# 3. Spreads ~3 noise lines across each of the 30 days, at random times (fixed seed, so it's repeatable).
# 4. Copies every planted line from answer_key.csv word for word, on its planned day.
# 5. Sorts everything by time and saves it as chat.jsonl (one message per line).
import sys; sys.path.insert(0, "..")  # shared code (common.py, systems.py) lives in the repo root
import csv, json, random, re
from common import router, ANSWER_MODEL, PROVIDER, CHAT_FILE, KEY_FILE

NOISE_PER_DAY = 3
BANNED = [
    # people, pets, places
    "andy", "luke", "john", "sam", "priya", "tom", "marcus", "ben", "duke",
    "london", "liverpool", "manchester", "brighton", "lisbon",
    # topics that belong to planted facts
    "coffee", "tea", "football", "rovers", "chelsea", "dentist", "vet", "beagle", "husky",
    "kibble", "salmon", "chicken", "cycle", "cycling", "bike", "tube", "cat", "cats", "allergic",
    "physio", "physiotherapist", "clinic", "manager", "captain", "conference", "curry", "thai",
    "arctic", "monkeys", "dad", "flat", "moved", "move", "ankle", "dog", "dogs", "puppy",
    # never-said facts
    "birthday", "car", "drive", "drove", "driving", "surname",
    # found in manual review of the first run
    "pool", "moving",
]

def is_clean(line):
    words = re.findall(r"[a-z]+", line.lower())
    return not any(w in BANNED for w in words) and not re.search(r"\d", line)

THEMES = ["to-dos and reminders", "moods and sleep", "weather and chores",
          "TV shows, books and podcasts", "groceries, emails and errands"]

def ask_for_noise():
    lines = []
    for theme in THEMES:  # 5 small batches: one big request ran out of room and returned nothing
        prompt = (
            f"Write 35 short chat messages (5 to 15 words each) that a man sends to his AI assistant about {theme}. "
            "Rules: no names of people or animals, no place names, no numbers or dates, no pets, "
            "no drinks, no sport, no vehicles or transport, no work details, no family, no food dishes. "
            "One message per line. No numbering, no quotes, nothing else."
        )
        r = router.chat.completions.create(
            model=ANSWER_MODEL, messages=[{"role": "user", "content": prompt}],
            max_tokens=8000, temperature=1.0, extra_body={"provider": PROVIDER},
        )
        text = r.choices[0].message.content
        if not text:
            raise SystemExit(f"Empty reply for '{theme}' (finish_reason={r.choices[0].finish_reason}). Run again.")
        lines += [l.strip(" -•*\t") for l in text.splitlines() if l.strip()]
    random.shuffle(lines)  # mix themes across the month
    return list(dict.fromkeys(lines))  # drop exact duplicates, keep order

def main():
    random.seed(42)
    raw = ask_for_noise()
    clean = [l for l in raw if is_clean(l)]
    print(f"LLM wrote {len(raw)} noise lines, {len(clean)} passed the banned-word filter")
    need = NOISE_PER_DAY * 30
    if len(clean) < need:
        raise SystemExit(f"Only {len(clean)} clean lines, need {need}. Run again.")

    messages = []
    for i, line in enumerate(clean[:need]):
        messages.append({"day": i // NOISE_PER_DAY + 1, "content": line, "planted_id": None})
    for row in csv.DictReader(open(KEY_FILE)):
        if row["day"]:  # never-said facts have no day and are never written
            messages.append({"day": int(row["day"]), "content": row["planted_text"], "planted_id": row["id"]})

    for m in messages:  # random time of day between 07:00 and 22:59
        m["timestamp"] = f"2026-06-{m['day']:02d}T{random.randint(7, 22):02d}:{random.randint(0, 59):02d}:00"
    messages.sort(key=lambda m: m["timestamp"])

    with open(CHAT_FILE, "w") as f:
        for n, m in enumerate(messages, 1):
            f.write(json.dumps({"id": n, "role": "user", **m}) + "\n")
    print(f"Wrote {len(messages)} messages to {CHAT_FILE}")

if __name__ == "__main__":
    main()
