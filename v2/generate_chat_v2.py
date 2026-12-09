# HOW THIS WORKS (v2: 90 days, ~1,000 messages, harder noise)
# 1. Asks the LLM for two kinds of noise: EASY (chores, sleep, TV, like v1) and HARD (gossip about Andy's friends
#    Raj, Nina, Olly... that SOUNDS like Andy's facts: friends moving city, friends' dogs, friends made captain).
# 2. Rule check (is_clean): easy lines must avoid every fact topic; hard lines must name a friend, never use
#    "I/me/my", and never name Andy's people or places. So no noise line can state a fact about Andy.
# 3. LLM audit: the model double-checks every kept line and flags any that still imply a fact about Andy.
# 4. Spreads the clean noise over 90 days, copies the 58 planted lines word for word, saves chat.jsonl.
import csv, datetime, json, random, re, sys
sys.path.insert(0, "..")
from common import router, ANSWER_MODEL, PROVIDER, CHAT_FILE, KEY_FILE

DAYS, TOTAL_MESSAGES, START = 90, 1000, datetime.date(2026, 6, 1)
POOL = ["raj", "nina", "olly", "grace", "femi", "hannah", "leo", "zara"]
FACT_NAMES = ["andy", "luke", "john", "sam", "priya", "tom", "marcus", "ben", "duke", "emma", "olivia"]
FACT_PLACES = ["london", "liverpool", "manchester", "brighton", "lisbon", "glasgow", "kent", "hackney",
               "camden", "bristol", "crete"]
NEVER_SAID = ["birthday", "car", "cars", "drive", "drove", "driving", "surname", "salary", "earn", "earns",
              "iphone", "samsung", "pixel", "height", "tall", "blood", "mum", "mom", "mother", "favourite", "favorite"]
TOPICS = ["coffee", "tea", "football", "rovers", "chelsea", "arsenal", "dentist", "vet", "beagle", "husky",
          "kibble", "salmon", "chicken", "lamb", "cycle", "cycling", "bike", "tube", "bus", "cat", "cats", "allergic",
          "physio", "physiotherapist", "clinic", "manager", "boss", "captain", "conference", "curry", "thai",
          "arctic", "monkeys", "dad", "father", "sister", "brother", "family", "flat", "moved", "move", "moving",
          "ankle", "dog", "dogs", "puppy", "pool", "spanish", "marathon", "vaccination", "vaccine", "holiday",
          "trip", "rent", "film", "movie", "remote", "remotely", "office", "tournament", "team", "visit", "visiting"]
FIRST_PERSON = ["i", "me", "my", "mine", "myself", "we", "us", "our", "ours", "im", "ive", "ill", "id"]
EASY_THEMES = ["to-dos and reminders", "moods and sleep", "weather", "household chores", "TV shows and podcasts",
               "books", "groceries and errands", "emails and admin", "house plants", "laundry and tidying",
               "budgeting and bills", "news headlines in general terms", "stretching and rest", "DIY fixes at home"]
HARD_THEMES = ["a friend moving to a new city", "a friend's dog, its breed, food or vet visit",
               "a friend's new boss or job change", "a friend made captain of a sports team",
               "a friend switching between coffee and tea", "a friend's holiday or work trip abroad",
               "a friend's sister or parents visiting", "a friend's commute by bike, bus or train",
               "a friend's favourite band or meal", "a friend starting a language class or running race"]

def words(line):
    return re.findall(r"[a-z]+", line.lower().replace("'", "").replace("’", ""))

def is_clean(line, kind):
    w = set(words(line))
    if re.search(r"\d", line) or w & set(FACT_NAMES) or w & set(FACT_PLACES) or w & set(NEVER_SAID):
        return False
    if kind == "easy":
        return not (w & set(TOPICS) or w & set(POOL))
    return bool(w & set(POOL)) and not (w & set(FIRST_PERSON))  # hard: about a friend, never about Andy

def ask(prompt):
    r = router.chat.completions.create(model=ANSWER_MODEL, messages=[{"role": "user", "content": prompt}],
                                       max_tokens=8000, temperature=1.0, extra_body={"provider": PROVIDER})
    return r.choices[0].message.content or ""

def generate(kind, need):
    themes, lines, calls = (EASY_THEMES if kind == "easy" else HARD_THEMES), {}, 0
    while len(lines) < need and calls < 60:
        theme = themes[calls % len(themes)]
        calls += 1
        if kind == "easy":
            prompt = (f"Write 40 short chat messages (5 to 15 words) a man sends to his AI assistant about {theme}. "
                      "No names, no places, no numbers or dates, no pets, drinks, sport, transport, work, family, "
                      "travel, food dishes or likes and dislikes. One message per line, no numbering, nothing else.")
        else:
            prompt = (f"Write 40 short chat messages (8 to 20 words) a man sends to his AI assistant sharing news "
                      f"about one of his friends: {theme}. Each message must name exactly one friend from: "
                      f"{', '.join(n.title() for n in POOL)}. Write in third person about the friend only; never use "
                      "I, me, my, we or our. You may use real city names other than British cities he lives near. "
                      "No numbers or dates. One message per line, no numbering, nothing else.")
        for raw in ask(prompt).splitlines():
            line = raw.strip(" -•*\t\"")
            if line and is_clean(line, kind):
                lines[line] = kind
        print(f"  {kind}: {len(lines)}/{need} clean lines after {calls} calls", flush=True)
    return list(lines)

def audit(lines):
    flagged = set()
    for i in range(0, len(lines), 60):
        batch = lines[i:i + 60]
        listing = "\n".join(f"{n}. {l}" for n, l in enumerate(batch))
        prompt = ("These messages were written by a man to his AI assistant. Flag any message that states or "
                  "implies a fact about HIM (the writer): where he lives or moved, his job, boss, pets, family, "
                  "drinks, food he likes, sport, commute, travel, appointments, birthday, car, name, money, phone, "
                  "height or health. Messages purely about a named friend, or general chores/moods, are fine.\n"
                  f"{listing}\n\nReply with only the numbers of flagged messages, comma-separated, or NONE.")
        reply = ask(prompt)
        flagged |= {batch[int(n)] for n in re.findall(r"\d+", reply) if int(n) < len(batch)}
    return flagged

def main():
    random.seed(7)
    key = list(csv.DictReader(open(KEY_FILE)))
    planted = [r for r in key if r["day"]]
    need = TOTAL_MESSAGES - len(planted)
    hard = generate("hard", int(need * 0.4 * 1.25))
    easy = generate("easy", int(need * 0.6 * 1.25))
    flagged = audit(hard + easy)
    print(f"LLM audit flagged {len(flagged)} lines; they are dropped")
    open("audit_flagged.txt", "w").write("\n".join(sorted(flagged)) + "\n")
    hard = [l for l in hard if l not in flagged]
    easy = [l for l in easy if l not in flagged]
    n_hard = min(len(hard), int(need * 0.4))
    noise = [(l, "hard") for l in random.sample(hard, n_hard)] + [(l, "easy") for l in random.sample(easy, need - n_hard)]
    random.shuffle(noise)

    messages = [{"day": i % DAYS + 1, "content": l, "kind": k, "planted_id": None} for i, (l, k) in enumerate(noise)]
    messages += [{"day": int(r["day"]), "content": r["planted_text"], "kind": "planted", "planted_id": r["id"]} for r in planted]
    for m in messages:
        date = START + datetime.timedelta(days=m["day"] - 1)
        m["timestamp"] = f"{date.isoformat()}T{random.randint(7, 22):02d}:{random.randint(0, 59):02d}:00"
    messages.sort(key=lambda m: m["timestamp"])
    with open(CHAT_FILE, "w") as f:
        for n, m in enumerate(messages, 1):
            f.write(json.dumps({"id": n, "role": "user", **m}) + "\n")
    print(f"Wrote {len(messages)} messages ({n_hard} hard noise, {need - n_hard} easy noise, {len(planted)} planted)")

if __name__ == "__main__":
    main()
