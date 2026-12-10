# Results and failures (from results.csv and review.csv)

## Results table (after the scoring fix, same rule for all systems)

| System | Score /30 | Stable /10 | Update+reversal /8 | Multi-hop /5 | Time-bound /4 | Never-said /3 | Avg prompt tokens | Avg retrieval s | Avg answer s | Answer-model cost /question |
|---|---|---|---|---|---|---|---|---|---|---|
| Baseline A (vector search, top 10) | 27 | 10 | 7 | 3 | 4 | 3 | 318 | 0.80 | 2.38 | $0.000032 |
| Baseline B (whole chat in prompt) | 26 | 10 | 7 | 3 | 3 | 3 | 2,459 | 0.00 | 3.16 | $0.000084 |
| Supermemory (defaults) | 26 | 10 | 7 | 3 | 3 | 3 | 511 | 0.73 | 1.29 | $0.000031 |
| Mem0 (defaults) | 25 | 10 | 7 | 2 | 3 | 3 | 362 | 0.46 | 1.15 | $0.000024 |

Total answer-model spend for all 120 answers: $0.0051 (OpenRouter, gpt-oss-20b on DeepInfra).
Vendor fees: $0 (both free tiers). Ingestion wait with defaults: Mem0 ~10 min, Supermemory 17.9 min.
Baseline A's retrieval time includes one embedding call per question.

## Why each system lost points (manual review, review.csv)

| System | Wrong | Retrieval failures (memory's fault) | Reasoning failures (model's fault) |
|---|---|---|---|
| Baseline A | 3 | 2 | 1 |
| Baseline B | 4 | 0 | 4 |
| Supermemory | 4 | 3 | 1 |
| Mem0 | 5 | 4 | 1 |

## Failures list

1. **Q13 "Is Andy playing football at the moment?" Every system said "unknown".** All four had the day-22
   "back playing football this Sunday" fact. Reasoning failure, and partly our question's fault: "at the moment"
   is 1 July, and the last mention is 22 June. Same for all systems, so it doesn't change the ranking.
2. **Q19 "Which city is Luke's vet in?" Mem0 answered "Liverpool" (stale and confident).** Mem0 retrieved the
   vet memory and the OLD "flat in Liverpool" memory, but not the move to London. Baseline A and Supermemory
   also missed the London hop but said "unknown".
3. **Q21 "Which city is Luke staying in during the conference?" Mem0 answered "Lisbon".** Brighton (Sam's city)
   wasn't retrieved; the model answered with Andy's location instead of Luke's. Confident and wrong.
4. **Q25 "Which city is Andy in on 26 June?" Mem0 and Supermemory answered "London".** Neither retrieved the
   Lisbon conference. Baseline B had it in the prompt and still said London (reasoning failure);
   Baseline A retrieved it and got it right.
5. **Q20 "Who is looking after Luke on 26 June?" Baseline B gave an empty answer** even after 2 retries,
   with the whole chat in front of it. Mem0 said "unknown" because it didn't retrieve the conference dates.
6. **Q07 "favourite band" was a scoring bug, not a memory failure.** The model wrote "Arctic Monkeys"
   (an invisible narrow space) for 3 systems. Fixed by normalising text and re-scoring every system.

## What this does and doesn't show

- On the question we set out to test (updates), there was **no difference**: every system scored 7/8.
- The 2-point spread (27 vs 25) is 2 questions out of 30. With one persona and one run, that is **not** evidence
  that any system is better in general.
- Our noise was far in meaning from the facts, which made plain vector search's job easier than in real chats.
