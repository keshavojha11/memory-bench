# v2 notes: what changed from v1 and why

Built by Claude while I was away, at my request ("do it without asking questions"). I reviewed it afterwards.

| | v1 | v2 | Why |
|---|---|---|---|
| History | 30 days, 125 messages, ~2.5K tokens | 90 days (1 Jun - 29 Aug 2026), ~1,000 messages, ~20K tokens | Memory tools are built for long histories; v1 was too easy |
| Noise | Easy only (sleep, chores, TV) | 60% easy + 40% HARD: gossip about friends (Raj, Nina, Olly...) that sounds like Andy's facts | v1 noise was far in meaning from facts, which flattered vector search |
| Facts | 40 | 67 (v1's 40 kept unchanged + 27 new) | Facts now change several times (manager Priya -> Tom -> Olivia, commute 5 changes, drink back to coffee) |
| Questions | 30 | 60: 15 stable, 16 update/reversal (8 "current value" + 8 "previous value"), 10 multi-hop, 10 time-bound, 9 never-said | Updates are the main question, so they get the most questions |
| Runs | 1 | 3 runs per system; report mean, lowest and highest | v1 couldn't tell a 2-point gap from luck |
| "As of" date | 1 July | 30 August | |
| Vendor accounts | user/namespace andy-bench-v1 | andy-bench-v2 (separate, v1 untouched) | |

Unchanged on purpose: same answering model, prompt (except the date), pinned provider, top-10 retrieval,
default vendor settings, dates written into message text, one ingest call per day, keyword scoring rule.

Dropped from v1: "Is Andy playing football at the moment?" (v1 review showed the wording was ambiguous).

Leak protection: rule check (hard lines must name a friend and never use I/me/my; easy lines avoid every fact
topic) + an LLM audit pass that flags any line implying a fact about Andy (flagged lines in audit_flagged.txt).

## What went wrong during the run, and how it was handled (disclose)
- Attempt 1 was stopped: the Mac went to sleep on battery at 02:34, which dropped network connections.
  Mem0's ingestion crashed at day 41 (after Mem0 had accepted day 41's data), and two requests hung ~36 min.
  This was our machine, not a vendor fault.
- In attempt 1, Baseline B returned 13 blank answers: with its ~20K-token prompt the model spent its whole
  2,000-token budget on hidden reasoning (finish_reason=length). v2 therefore uses MAX_TOKENS=8000 for ALL systems.
- All attempt-1 answers are archived in archive_attempt1/ and not used. Every system was re-run from scratch
  with identical settings, under `caffeinate` to keep the Mac awake.
- Mem0 resumed from day 42 using a progress file, so days 1-41 were not stored twice.
- Supermemory finished processing all 90 documents in 18.7 min before the sleep, so it was not re-ingested.
- Attempt 2: Baseline A and Supermemory completed (180 answers each). Baseline B and Mem0 stopped on
  "429 Too Many Requests" from DeepInfra (we ran 4 systems in parallel, B with 20K-token prompts).
  Fix for all systems: answer() now waits and retries on 429 / dropped connections; answer_seconds times only the
  successful call. B and Mem0 were re-run from scratch; A and Supermemory answers kept (same settings).
- Total answering spend is tracked per answer in answers_*.jsonl (answer_cost_usd).
- Attempt 3: B stopped at 167/180 and Mem0 at 113/180 after >5 min of continuous 429s. run_v2.py now RESUMES
  (keeps saved answers, fills only the missing ones) and the retry patience is ~19 min for all systems.
  Missing answers were filled one system at a time to keep load low. No answer was ever re-asked to get a
  better result: each (run, question) pair is answered once and kept.
- Even with an 8,000-token budget, Baseline B returned 4 blank answers (model "thought" past the limit on its
  20K-token prompt). Counted as wrong (reasoning failure), not retried further: a real cost of stuffing the
  whole history into the prompt.
- Scoring fix found in review (same rule for all systems, like v1's Arctic Monkeys fix): one answer gave Emma's
  visit as "2026-07-03 to 2026-07-05", which is correct but has no standalone "3"/"5". Accepted ISO day/month
  numbers ("03", "05", "09") for the two day-number questions (Q46 sister's visit, Q51 vaccination) and re-scored.
- Judgement calls kept strict, as designed: "his sister" for "Who is looking after Luke in Crete?" is marked wrong
  (the multi-hop asks for the name, Emma). Supermemory's "Bike, tube when it rains" for the commute is marked right.

## Failure review (2026-12-08)
All 213 wrong answers were reviewed by Claude at my request (not by me personally); details in failures_v2.md.
No answer-key errors. Two hedged answers kept as right under the fixed keyword rule (SM Q23, Mem0 Q46);
strict marking gives SM 46.0, Mem0 42.3, baselines 39.3, the same ranking.
