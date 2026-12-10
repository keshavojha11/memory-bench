# Memory Bench

I test AI memory tools on the same 90-day chat with one made-up person, Andy. Every tool gets the same
1,000 messages, the same 60 questions, the same answering model and the same keyword scoring. No AI judge.

## Studies

| # | Study | Finding | Read |
|---|---|---|---|
| 1 | **Mem0 and Supermemory vs two free baselines** | On the long chat, Supermemory (47.0) and Mem0 (43.3) beat vector search and a whole-chat prompt (39.3 each). On the short chat they did not. | [Article](https://keshavojha11.github.io/memory-bench/) |
| 2 | **obsidian-wiki** (local, no LLM) | One page per message scored 33.3; one page per day scored 19.3. Keyword search loses to look-alike gossip. | [Report (PDF)](reports/obsidian-wiki-eval.pdf) |
| 3 | **Lighthouse Memory** (local SDK) | One memory per day scored 20.7; one memory per message scored 43.3. Restore from a snapshot worked (1,000 of 1,000). Forget does not stick. | [Article](https://keshavojha11.github.io/memory-bench/lighthouse/) · [Report (PDF)](reports/lighthouse-claims.pdf) |

**The pattern so far:** for both local tools, how the chat was split into memories mattered more than the tool.
One memory per day buries each fact in a day of 10 to 14 messages.

## Leaderboard: long test (60 questions, mean of 3 runs)

| System | Where it runs | Stored as | Results used | Score /60 |
|---|---|---|---|---|
| Supermemory | hosted | one document per day | 10 (default) | **47.0** |
| Lighthouse Memory | local | one memory per message | 10 | 44.3 |
| Mem0 | hosted | one add per day | 10 (default) | 43.3 |
| Lighthouse Memory | local | one memory per message | 5 (default) | 43.3 |
| Lighthouse Memory | local | one memory per message | 20 | 42.0 |
| Baseline A: vector search | local index, hosted embeddings | each message | 10 | 39.3 |
| Baseline B: whole chat in the prompt | none | all 1,000 messages | all | 39.3 |
| obsidian-wiki | local | one page per message | default | 33.3 |
| Lighthouse Memory | local | one memory per day | 10 | 22.3 |
| Lighthouse Memory | local | one memory per day | 5 (default) | 20.7 |
| obsidian-wiki | local | one page per day | default | 19.3 |

Per-run scores, scores by question type, speed, tokens and cost: [`v2/results.csv`](v2/results.csv) and
[`lighthouse_claims/scorecard.md`](lighthouse_claims/scorecard.md). Lighthouse ran with the hosted service's
search settings (hybrid search, local embeddings), set explicitly in the SDK. Short test (30 days, 30 questions): [`v1/`](v1/).

## How the benchmark works

1. **Facts first.** Andy's facts are written before the chat: facts that stay the same, facts that change (his manager changes twice), facts that change back, and things he never said.
2. **The chat.** 90 days, 1,000 messages. The facts are hidden among everyday noise, and about 40% of the noise is gossip about friends that looks like Andy's facts ("Olly walks the stairs and then takes the metro to the office."). A check proves every fact appears exactly once, on its planned day, with no leaks.
3. **60 questions** in five types: 15 stable, 16 update or reversal, 10 multi-hop, 10 time-bound, 9 never-said (the right answer is "unknown").
4. **Same answering step for everyone.** Each system returns its memories; `openai/gpt-oss-20b` (OpenRouter, pinned to DeepInfra, temperature 0) answers with the same prompt (`common.py`).
5. **Keyword scoring.** An answer is right if it contains the accepted words as whole words (`score.py`). Wrong answers are reviewed by hand: was the memory not found, or found and misread?
6. **3 runs** per system; the mean is reported with the lowest and highest run.

## Read this first
- One synthetic persona and one small answering model. Tools ran on default settings unless the table says otherwise.
- Built with AI help: Claude (via Claude Code) wrote the code, generated the dataset, drafted the facts and questions, and reviewed the failures, at my request. I chose the research question, wrote predictions before the first run ([`v1/predictions.md`](v1/predictions.md)) and checked the results.
- Tool makers: if a setup is unfair to you, open an issue. I will re-run it and publish the correction.

## Layout

```
common.py, systems.py, score.py     shared answering step, system registry, keyword scoring
baseline_a.py, baseline_b.py        the two free baselines
mem0_system.py, supermemory_system.py, obsidian_wiki_system.py, lighthouse_system.py
                                    one adapter per memory tool
check_keys.py                       tests your API keys
v1/                                 short test: 30 days, 125 messages, 30 questions, 1 run
v2/                                 long test: 90 days, 1,000 messages, 60 questions, 3 runs
lighthouse_claims/                  Lighthouse tests: one memory per message, restore, forget
lighthouse_node/                    small Node bridge to the Lighthouse SDK
reports/                            PDF reports (HTML source next to each)
writeup/                            source of the web articles; each build checks its numbers against the result files
```

Each folder has its own README.

## Reproduce

```bash
python3.12 -m venv .venv && .venv/bin/pip install mem0ai supermemory openai python-dotenv obsidian-wiki
cp .env.example .env               # MEM0_API_KEY, SUPERMEMORY_API_KEY, OPENROUTER_API_KEY
.venv/bin/python check_keys.py     # tests each key

# Long test (v2)
cd v2 && export BENCH_ID=andy-bench-v2 TODAY=2026-08-30 MAX_TOKENS=8000
../.venv/bin/python verify_v2.py             # every fact in the chat exactly once, no leaks
../.venv/bin/python run_v2.py supermemory    # also: mem0, baseline_a, baseline_b, obsidian_wiki(_msg), lighthouse(_k10)
../.venv/bin/python score_v2.py              # keyword scoring -> results.csv
python3 show_v2.py Q22                       # one question, every system: retrieved text and answer (no API calls)
cd ..

# Lighthouse Memory (local SDK, no Lighthouse key; needs Node)
(cd lighthouse_node && npm install)
cd lighthouse_claims
../.venv/bin/python t1_messages.py          # one memory per message: 60 questions x 3 runs, 5/10/20 results
../.venv/bin/python t2_restore.py           # snapshot, restore into empty indexes, compare search
../.venv/bin/python t3_forget.py            # forget 5 memories, then rebuild and restore
../.venv/bin/python scorecard.py            # scorecard.md from the result files
cd ..

# Short test (v1)
cd v1
../.venv/bin/python verify_chat.py
../.venv/bin/python run.py                  # ask all 30 questions -> answers.jsonl
../.venv/bin/python ../score.py             # keyword scoring -> results.csv
```

The chat files are canonical: they were built with LLM-written noise, so regenerating gives different noise.
Running against the vendors creates memories in your own accounts. Re-runs will not match exactly: the
answering model is not perfectly repeatable even at temperature 0.

## License
Code: MIT ([`LICENSE`](LICENSE)). Data (chat files, questions, answers): CC BY 4.0.
