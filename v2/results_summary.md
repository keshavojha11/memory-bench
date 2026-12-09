# v2 results (from v2/results.csv, after review; mean of 3 runs, 60 questions)

| System | Mean /60 | Lowest-highest run | Stable /15 | Update+reversal /16 | Multi-hop /10 | Time-bound /10 | Never-said /9 | Avg prompt tokens | Answer cost /question |
|---|---|---|---|---|---|---|---|---|---|
| Supermemory (defaults) | **47.0** | 47-47 | 13.0 | **14.3** | **5.0** | 5.7 | 9 | 1,102 | $0.000083 |
| Mem0 (defaults) | **43.3** | 43-44 | 13.0 | 9.0 | 4.0 | **8.3** | 9 | 344 | $0.000031 |
| Baseline A (vector search) | **39.3** | 39-40 | 11.0 | 11.0 | 2.7 | 5.7 | 9 | 341 | $0.000031 |
| Baseline B (whole chat) | **39.3** | 39-40 | 11.7 | 10.0 | 2.7 | 6.0 | 9 | 20,243 | $0.000509 |

Total answering spend for 720 answers: ~$0.12. Vendor fees: $0 (free tiers).

## v1 vs v2 in one table (percent correct)

| System | v1 (30 days, easy noise, 30 Q, 1 run) | v2 (90 days, hard noise, 60 Q, 3 runs) |
|---|---|---|
| Baseline A | 90% (27/30) | 66% (39.3/60) |
| Baseline B | 87% (26/30) | 66% (39.3/60) |
| Supermemory | 87% (26/30) | **78%** (47.0/60) |
| Mem0 | 83% (25/30) | **72%** (43.3/60) |

## What changed and why it matters
- At small scale (v1) the free baselines tied or beat the paid tools. At 8x the history with realistic noise (v2),
  both paid tools pulled ahead of both baselines, and the gap is far bigger than run-to-run wobble (0-1 points).
- Supermemory is strongest on UPDATES (14.3/16): it merges changes into one current memory.
- Mem0 is WEAKEST on updates (9.0/16, below both baselines) but best on time-bound questions (8.3/10).
  Its update misses were confident: "Salmon" for Luke's food (now lamb), "Femi" as captain (a friend from the noise).
- Baseline B saw everything yet said "unknown" to his drink (Q18) and commute (Q23) in every run, where
  Supermemory got both and Mem0 got the commute. (Andy's job, Q03, was missed by ALL four systems.)
  with a 20K-token prompt the model loses details. Its prompts were ~59x longer than Mem0's or Baseline A's
  (20,243 vs ~342 tokens) and cost ~16x more per answer ($0.000509 vs $0.000031).
- Baseline A was hurt by the hard noise: e.g. "What is the name of Andy's dog?" returned friends' dog gossip.
- Every system scored 9/9 on never-said questions: no system invented a birthday, car or surname.

## Limits (still true)
One synthetic persona, one dataset, default settings, one answering model (gpt-oss-20b), keyword scoring with
two rule fixes found in review (applied to all systems). See notes_v2.md for every problem during the run.
