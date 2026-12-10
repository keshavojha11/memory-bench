# Lighthouse Memory: claims scorecard

SDK @lighthouse-ai/* 0.4.1, BatchedEngine, embedder local:Xenova/all-MiniLM-L6-v2, local-fs storage.
Dataset: v2 (90 days, 1,000 messages, 60 questions, 3 runs). Answering model and scoring shared with every system.

| # | Claim (docs.lighthouse.storage) | Result | Verdict |
|---|---|---|---|
| 1 | "Recall by meaning"; a memory should be "understandable without conversation context" | One memory per message: **43.3/60** (runs 44, 43, 43); one memory per day: 20.7/60 (runs 21, 20, 21). Mem0 43.3, Supermemory 47.0, baselines 39.3 / 39.3 | PASS when used as documented |
| 2 | Store "can be restored on a brand-new machine from just a snapshot CID" | Snapshot CID: 1000/1000 memories in 0.09 s, same 5 results for 60/60 questions (exact order 59/60). From batches only: 1000/1000 in 0.18 s, 60/60 | PASS (local folder, not network) |
| 3 | Forget: "only edits the index - no tombstone ... comes back on memory_rebuild_index, and remains in any earlier memory_snapshot_index CID" | 5 memories forgotten: removed from search 5/5; still in stored batches 5/5; back after rebuild 5/5; back after older snapshot 5/5 | WORKS AS DOCUMENTED (privacy gap) |
| 4 | Default recall limit 5 | 5: 43.3 · 10: 44.3 · 20: 42.0 (/60). Prompt tokens 228 / 334 / 549 | PASS (10 slightly better) |

## Test 1 detail (one memory per message)
| Limit | Total /60 | Stable /15 | Changing /16 | Multi-hop /10 | Dates /10 | Never said /9 | Search misses | Cost (180 answers) |
|---|---|---|---|---|---|---|---|---|
| 5 | 43.3 | 12.0 | 12.0 | 3.0 | 7.3 | 9.0 | 45 of 50 | $0.0041 |
| 10 | 44.3 | 12.0 | 11.3 | 4.0 | 8.0 | 9.0 | 41 of 47 | $0.0059 |
| 20 | 42.0 | 10.7 | 11.0 | 4.3 | 7.0 | 9.0 | 35 of 54 | $0.0092 |

One memory per day, for comparison: 5 results 20.7/60 (runs 21, 20, 21), 10 results 22.3/60 (runs 22, 22, 23).

## Hosted service bug (not scored)
Memory dashboard "Flush to Lighthouse" -> HTTP 403 "Trial expired. Your trial period has expired. Please upgrade to a
paid plan", while the connected Storage account shows "You have 14 days left in your 14-day free trial" (2026-12-10).
