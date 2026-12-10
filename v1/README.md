# v1: short test

The first, smaller test: 30 days, 125 messages, 37 planted lines, 30 questions, 1 run.
All systems scored close together, which is why the long test ([`../v2/`](../v2/)) was built.

| System | Score /30 |
|---|---|
| Baseline A: vector search, top 10 | **27** |
| Baseline B: whole chat in the prompt | 26 |
| Supermemory | 26 |
| Mem0 | 25 |
| obsidian-wiki, one page per day | 24 |
| obsidian-wiki, one page per message | 21 |
| Lighthouse Memory, one memory per day, 10 results | 21 |
| Lighthouse Memory, one memory per day, 5 results | 18 |

| File | What it is |
|---|---|
| `persona.md`, `answer_key.csv` | Andy's facts, written before the chat |
| `chat.jsonl`, `questions.json` | The chat and the 30 questions with accepted words |
| `predictions.md` | My predictions, written before the run |
| `answers.jsonl` | Every answer from the first four systems, with the text each one retrieved |
| `answers_*_v1.jsonl` | Answers from systems added later (obsidian-wiki, Lighthouse) |
| `scored_answers.csv`, `results.csv` | Scores (`../score.py`) |
| `review.csv`, `failures.md` | Review of every wrong answer |
| `generate_chat.py`, `verify_chat.py` | Build the chat; check every fact is in it exactly once, with no leaks |
| `run.py`, `run_v1_extra.py`, `show.py` | Run the test; replay one question for every system |
| `dry_run.py`, `ask.py`, `explore_vectors.py` | Small tools used while building it |

Run everything from this folder: `../.venv/bin/python run.py`, then `../.venv/bin/python ../score.py`.
