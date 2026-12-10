# v2: long test

The main test: 90 days (1 June to 29 August 2026), 1,000 messages, 58 planted lines, 60 questions, 3 runs per system.
About 40% of the noise is look-alike gossip about Andy's friends. What changed from v1 and why: [`notes_v2.md`](notes_v2.md).

| File | What it is |
|---|---|
| `chat.jsonl`, `answer_key.csv`, `questions.json` | The chat, the facts, and the 60 questions with accepted words |
| `answers_<system>.jsonl` | Every answer with the text the system retrieved (Baseline B's file is large: it holds the whole prompt) |
| `scored_answers.csv`, `results.csv`, `results_summary.md` | Scores per answer and per system |
| `failures_v2.md` | Review of the wrong answers |
| `audit_flagged.txt` | The 117 noise lines the leak check removed |
| `archive_obsidian_daytitles/` | obsidian-wiki's first per-day run, which had a mistake on our side (custom page titles). Kept for the record |
| `generate_chat_v2.py`, `verify_v2.py` | Build the chat; check every fact is in it exactly once, with no leaks |
| `run_v2.py`, `score_v2.py`, `show_v2.py` | Run, score, and replay one question for every system |
| `retrieval_check.py` | For each question: did search return the message with the answer? |

Run everything from this folder:

```bash
export BENCH_ID=andy-bench-v2 TODAY=2026-08-30 MAX_TOKENS=8000
../.venv/bin/python run_v2.py supermemory    # or mem0, baseline_a, baseline_b, obsidian_wiki, obsidian_wiki_msg, lighthouse, lighthouse_k10
../.venv/bin/python score_v2.py
python3 show_v2.py Q22
```
