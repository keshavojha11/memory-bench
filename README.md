# Do paid AI memory tools beat a free baseline?

Mem0 and Supermemory (default settings) tested against two free baselines on a synthetic chat about one
made-up person, Andy. Same answering model and prompt for every system. Keyword scoring, no AI judge.

**Write-up (method, diagrams, failures, limits):** https://keshavojha11.github.io/memory-bench/

**Lighthouse Memory follow-up:** https://keshavojha11.github.io/memory-bench/lighthouse/ (report: `reports/lighthouse-claims.pdf`).
Same long test: one memory per day scored 20.7/60, one memory per message 43.3/60. Restore from a snapshot: 1,000/1,000.

| | Short test (v1) | Long test (v2) |
|---|---|---|
| Chat | 30 days, 125 messages | 90 days, 1,000 messages, incl. look-alike gossip about friends |
| Questions | 30, 1 run | 60, 3 runs (mean) |
| Baseline A: vector search, top 10 | **27** /30 | 39.3 /60 |
| Baseline B: whole chat in the prompt | 26 | 39.3 |
| Supermemory | 26 | **47.0** |
| Mem0 | 25 | 43.3 |

## Read this first
- One synthetic persona, default vendor settings (not tuned), one small answering model (`openai/gpt-oss-20b`).
- Built with AI help: Claude (via Claude Code) wrote the code, generated the dataset, drafted the facts and
  questions, and reviewed the failures, at my request. I chose the question, made predictions before each run
  (`predictions.md`) and checked the results.
- Mem0, Supermemory: if the setup is unfair to you, open an issue. I will re-run it and publish the correction.

## Systems
- **Baseline A**: embeds each message with `openai/text-embedding-3-small`, returns the 10 closest, word for word.
- **Baseline B**: puts every message into the prompt.
- **Mem0**: hosted platform, `mem0ai` 2.2.1. One `add()` per day; default `search()` (10 results).
- **Supermemory**: `supermemory` 5.0.1. One document per day; default `dynamic` processing, default `hybrid` search (10 results).
- **obsidian-wiki** (added later, see `reports/obsidian-wiki-eval.pdf`): `obsidian-wiki` 2026.12.4, default settings, local, no LLM or embeddings. `Memory.add()` then the default `context()` call. Two variants: one page per day, and one page per message.
- **Lighthouse Memory** (added later, see `reports/lighthouse-claims.pdf`): SDK `@lighthouse-ai/*` 0.4.1 run locally in Node (batched engine, `flushEvery` 10, local `all-MiniLM-L6-v2` embeddings, local-folder storage; the hosted service failed with "Trial expired"). One memory per day (`lighthouse`, `lighthouse_k10`) and one memory per message (`lighthouse_claims/`), plus restore and forget tests.
- **Answering, all systems**: `openai/gpt-oss-20b` via OpenRouter, pinned to DeepInfra, temperature 0, shared prompt in `common.py`.

## Layout
| Path | What it is |
|---|---|
| `common.py`, `systems.py`, `baseline_a.py`, `baseline_b.py`, `mem0_system.py`, `supermemory_system.py` | The four systems and the shared answering step (used by v1 and v2) |
| `persona.md`, `answer_key.csv`, `questions.json`, `chat.jsonl` | v1 dataset: facts written first, then the chat |
| `answers.jsonl`, `scored_answers.csv`, `results.csv`, `review.csv`, `failures.md` | v1 raw answers, scores, and the review of every wrong answer |
| `v2/chat.jsonl`, `v2/answer_key.csv`, `v2/questions.json` | v2 dataset (1,000 messages, 67 facts, 60 questions) |
| `v2/answers_*.jsonl` | Every v2 answer with the text each system retrieved (Baseline B's file is large: it holds the whole prompt) |
| `v2/scored_answers.csv`, `v2/results.csv`, `v2/results_summary.md`, `v2/failures_v2.md` | v2 scores and the failure review |
| `v2/audit_flagged.txt` | The 117 noise lines the leak audit dropped |
| `obsidian_wiki_system.py`, `reports/obsidian-wiki-eval.pdf` (source: `.html`) | obsidian-wiki: the system (both variants) and the results report |
| `v2/answers_obsidian_wiki.jsonl`, `v2/answers_obsidian_wiki_msg.jsonl`, `answers_obsidian_wiki*_v1.jsonl` | obsidian-wiki answers with retrieved text (v2 long test; v1 short test). `v2/archive_obsidian_daytitles/` holds the flawed first per-day run |
| `lighthouse_node/bridge.mjs`, `lighthouse_system.py` | Lighthouse Memory: a small Node bridge to the SDK, and the Python client used by `run_v2.py` |
| `v2/answers_lighthouse*.jsonl`, `answers_lighthouse*_v1.jsonl`, `v2/retrieval_check.py` | Lighthouse, one memory per day: answers, and the check of whether search returned the needed message |
| `lighthouse_claims/` | Lighthouse claims tests: one memory per message (`t1_messages.py`, 5/10/20 results), restore (`t2_restore.py`), forget (`t3_forget.py`), `scorecard.md`, and every result in `results/` |
| `reports/lighthouse-claims.pdf` (source: `.html`), `writeup/lighthouse/` | Lighthouse report, and the source of its web write-up (`writeup/lighthouse/build.py` checks every number against the result files) |
| `predictions.md` | My predictions, written before the v1 run |
| `writeup/` | Source of the web write-up (`python3 writeup/build.py`) |

## Reproduce
```bash
python3.12 -m venv .venv && .venv/bin/pip install mem0ai supermemory openai python-dotenv obsidian-wiki
cp .env.example .env               # MEM0_API_KEY, SUPERMEMORY_API_KEY, OPENROUTER_API_KEY
.venv/bin/python check_keys.py     # tests each key

# v1: short test
.venv/bin/python verify_chat.py    # every planted fact is in chat.jsonl exactly once, no leaks
.venv/bin/python run.py            # ingest (vendors: once, 10-20 min), ask all 30 questions -> answers.jsonl
.venv/bin/python score.py          # keyword scoring -> results.csv
.venv/bin/python show.py Q19       # one question: retrieved text and answer for every system

# v2: long test
cd v2 && export BENCH_ID=andy-bench-v2 TODAY=2026-08-30 MAX_TOKENS=8000
../.venv/bin/python verify_v2.py
../.venv/bin/python run_v2.py supermemory    # also: mem0, baseline_a, baseline_b, obsidian_wiki(_msg), lighthouse(_k10)
../.venv/bin/python score_v2.py
python3 show_v2.py Q22                       # replays saved answers, no API calls

# Lighthouse Memory (local SDK, no Lighthouse key needed; needs Node)
cd ..                                        # back to the repo root
(cd lighthouse_node && npm install)
cd lighthouse_claims
../.venv/bin/python t1_messages.py          # one memory per message, 60 questions x 3 runs, 5/10/20 results
../.venv/bin/python t2_restore.py           # snapshot, restore into empty indexes, compare search
../.venv/bin/python t3_forget.py            # forget 5 memories, then rebuild and restore
../.venv/bin/python scorecard.py            # scorecard.md from the result files
```
The chat files are canonical: `generate_chat.py` / `generate_chat_v2.py` built them with LLM-written noise,
so regenerating gives different noise. Running against the vendors creates memories in your own accounts.
Re-runs will not match exactly: the answering model is not perfectly repeatable even at temperature 0.

## License
Code: MIT (`LICENSE`). Data (chat files, questions, answers): CC BY 4.0.
