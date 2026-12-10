# obsidian-wiki: Memory Benchmark Results

Prepared for Aarav (obsidian-wiki maintainer) by Keshav Ojha, 10 December 2026.

## Summary

- obsidian-wiki scored **33.3/60** with one page per message and **19.3/60** with one page per day.
- That puts it behind both free baselines (39.3) and both paid tools (Supermemory 47.0, Mem0 43.3).
- Almost every miss was a **retrieval** problem. The search never returned the right message, so the model never saw it.
- It was the **cheapest and simplest** system tested, and it **never made anything up**.

## Setup

| Item | Value |
|---|---|
| Package | obsidian-wiki 2026.12.4 (pip), default settings |
| Ingest | `Memory.add()`, raw chat text, no curation |
| Retrieval | `Memory.context(question)`, default 8,000-token budget |
| Data | Synthetic 90-day chat about one person ("Andy"): 1,000 messages, with look-alike gossip about his friends |
| Questions | 60 questions, 3 runs each, the same answering model (gpt-oss-20b) for every system |
| Variants | **Per day**: one page per day (about 11 messages). **Per message**: one page per message. |

## Results

Long test: mean score out of 60, over 3 runs.

| System | Total /60 | Stable facts /15 | Changing facts /16 | Multi-hop /10 | Dates /10 | Never said /9 |
|---|---|---|---|---|---|---|
| Supermemory | **47.0** | 13.0 | **14.3** | **5.0** | 5.7 | 9 |
| Mem0 | 43.3 | 13.0 | 9.0 | 4.0 | **8.3** | 9 |
| Baseline A (vector search) | 39.3 | 11.0 | 11.0 | 2.7 | 5.7 | 9 |
| Baseline B (whole chat in prompt) | 39.3 | 11.7 | 10.0 | 2.7 | 6.0 | 9 |
| **obsidian-wiki, per message** | **33.3** | 10.3 | 7.0 | 0.3 | 6.7 | 9 |
| obsidian-wiki, per day | 19.3 | 5.0 | 5.3 | 0.0 | 0.0 | 9 |

Individual runs: per message 33, 32, 35. Per day 19, 21, 18.

Short test (30 days, 30 questions, 1 run): Baseline A 27, Supermemory 26, Baseline B 26, Mem0 25, obsidian-wiki per day 24, per message 21.

## What worked

- **Cheapest system tested.** All 180 answers cost $0.016 per message and about $0.03 per day.
- **Fast and local.** Search takes 0.1 to 0.3 s on a laptop, with no API keys, no embeddings and no setup.
- **No made-up answers.** It scored 9/9 on questions about things never said in the chat.
- **Smaller pages help a lot.** Moving from per day to per message took the score from 19.3 to 33.3, and dates from 0 to 6.7/10.
- **Got a "latest value" question right with small pages.** "What does Luke eat now?" was answered correctly ("lamb") in all 3 per-message runs. The per-day version said "salmon" every time.

## What broke

Retrieval caused almost every failure:

- **Per message:** 66 of the 80 wrong answers never had the needed message in the context.
- **Per day:** about 113 of the 122 wrong answers never had the needed message in the context.

1. **Different words, same meaning.** Questions say "Andy" and "get to work". Andy writes "I" and "back on the bike". Keyword ranking cannot connect them.
2. **No sense of "latest".** For "How does Andy get to work now?", it returned the 31 July bus message but missed the newer 19 August bike message.
3. **Multi-hop fails completely (0.3/10).** Keyword search returns pages for one fact but cannot join two separate facts.
4. **Noise outranks the real fact (per day).** Pages full of friends' gossip ("Raj bikes to the office") matched the question's words better than the page with Andy's one real line.
5. **Dates match the wrong way (per day).** "Where is Andy on 14 August?" pulled pages dated the 14th of June, July and August. It missed the "10 to 17 August" Crete booking.

## What's lacking

- **No semantic matching.** There are no embeddings, so it fails whenever the question and the chat use different words.
- **No time awareness.** Nothing ranks newer information higher, which is why changing facts score low.
- **No owner awareness.** It does not link "I/my" in the chat to the person the questions name.
- **No date understanding.** Dates are matched as plain words, not as dates or ranges.
- **No fact merging.** Supermemory keeps one memory that tracks a fact's whole history ("chicken, then salmon, then lamb"). obsidian-wiki stores raw pages only.

## What can be fixed

| Fix | Problem it addresses | Expected gain |
|---|---|---|
| Optional embedding fallback when keyword overlap is low | Different words, same meaning | Largest. This is the main gap to Baseline A. |
| Rank newer pages higher for "now", "currently" and "latest" questions | No sense of "latest" | Changing facts (7.0/16) |
| Treat "I/my" as the vault owner's name | Owner not linked | Stable and changing facts |
| Parse dates and date ranges in the question | Wrong date matches | Dates (per day was 0/10) |
| Recommend small pages (one per message or fact) in the docs for raw-chat use | Noise outranks the real fact | Already shown: 19.3 to 33.3 |

## Caveats

- **This is not the intended workflow.** The docs say an agent should curate pages (`/wiki-ingest`, `remember()`). This test fed in raw chat. The curated flow has not been tested yet.
- **One page per message was my choice, not a default.** The per-day setup is the like-for-like comparison with how Mem0 and Supermemory were fed.
- **One synthetic dataset, one answering model, keyword scoring.** All results come from this single setup.
- **The first per-day attempt was flawed and was re-run.** Its custom `day-NN` page titles misled the date search. The 19.3 comes from the re-run with default titles.

## Next steps

- I'm happy to test the curated flow (`remember()` and `/wiki-ingest`) next, if that is the fairer comparison.
- I'm also happy to re-run the full benchmark after any of these fixes ship.

## Links

- **This report and the raw data:** https://github.com/keshavojha11/memory-bench/tree/main/reports
- **obsidian-wiki setup code:** https://github.com/keshavojha11/memory-bench/blob/main/obsidian_wiki_system.py
- **Every answer, with the text obsidian-wiki returned:** https://github.com/keshavojha11/memory-bench/tree/main/v2 (files `answers_obsidian_wiki_msg.jsonl` and `answers_obsidian_wiki.jsonl`)
- **Full benchmark write-up (Supermemory, Mem0, baselines):** https://keshavojha11.github.io/memory-bench/
