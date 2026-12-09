# HOW THIS WORKS
# 1. Reads raw answers (answers.jsonl) and the questions' accepted words (questions.json). No LLM, no AI judge.
# 2. An answer is RIGHT if, for every "accept" group, at least one accepted word appears as a whole word.
#    Whole-word matching means "tea" does not match "team"; text is normalised first (special spaces/dashes -> plain).
# 3. It also flags STALE answers (they mention an old value, e.g. "Liverpool") for manual review only.
# 4. Writes scored_answers.csv (one row per answer, to review wrong ones) and results.csv (one row per system:
#    score, score by type, average latency, average prompt tokens, answer-model cost per question).
import csv, json, re, unicodedata
from collections import defaultdict
from common import load_questions

TYPES = ["stable", "update+reversal", "multi-hop", "time-bound", "never-said"]

def normalise(text):
    # Models sometimes write look-alike characters (e.g. U+202F narrow no-break space, U+2011 no-break hyphen).
    # NFKC turns special spaces into plain spaces; the regex turns every kind of dash into a plain "-".
    text = unicodedata.normalize("NFKC", text)
    return re.sub(r"[‐-―]", "-", text).lower()

def has_word(text, phrase):
    return re.search(r"\b" + re.escape(phrase) + r"\b", normalise(text)) is not None

def is_correct(answer, q):
    return all(any(has_word(answer, word) for word in group) for group in q["accept"])

def type_bucket(q_type):
    return "update+reversal" if q_type in ("update", "reversal") else q_type

def main():
    questions = {q["id"]: q for q in load_questions()}
    rows = [json.loads(line) for line in open("answers.jsonl")]

    scored = []
    for r in rows:
        q = questions[r["id"]]
        scored.append({"system": r["system"], "id": r["id"], "type": type_bucket(q["type"]),
                       "question": q["question"], "expected": q["answer"], "answer": r["answer"],
                       "correct": int(is_correct(r["answer"], q)),
                       "stale_flag": int(any(has_word(r["answer"], s) for s in q["stale"])),
                       "retrieval_seconds": r["retrieval_seconds"], "answer_seconds": r["answer_seconds"],
                       "prompt_tokens": r["prompt_tokens"], "answer_cost_usd": r["answer_cost_usd"] or 0})
    with open("scored_answers.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=scored[0].keys())
        w.writeheader()
        w.writerows(scored)

    by_system = defaultdict(list)
    for s in scored:
        by_system[s["system"]].append(s)
    with open("results.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["system", "score", "out_of"] + TYPES +
                   ["avg_retrieval_s", "avg_answer_s", "avg_prompt_tokens", "answer_cost_per_q_usd"])
        for name, items in by_system.items():
            n = len(items)
            per_type = [f"{sum(i['correct'] for i in items if i['type'] == t)}/{sum(1 for i in items if i['type'] == t)}"
                        for t in TYPES]
            w.writerow([name, sum(i["correct"] for i in items), n] + per_type + [
                round(sum(i["retrieval_seconds"] for i in items) / n, 2),
                round(sum(i["answer_seconds"] for i in items) / n, 2),
                round(sum(i["prompt_tokens"] for i in items) / n),
                f"{sum(i['answer_cost_usd'] for i in items) / n:.6f}"])
    print(open("results.csv").read())

if __name__ == "__main__":
    main()
