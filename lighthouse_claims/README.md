# Lighthouse Memory tests

Write-up: [article](https://keshavojha11.github.io/memory-bench/lighthouse/) · [report (PDF)](../reports/lighthouse-claims.pdf) · [scorecard](scorecard.md)

Lighthouse's SDK (`@lighthouse-ai/*` 0.4.1) ran locally through [`../lighthouse_node/bridge.mjs`](../lighthouse_node/bridge.mjs):
batched engine, local `all-MiniLM-L6-v2` embeddings, hybrid search (0.7 x cosine + 0.3 x keyword), memories stored in a local folder.
No Lighthouse key is used. The hosted service returned "Trial expired" ([`results/hosted_bug.md`](results/hosted_bug.md)).

| Test | Script | Result |
|---|---|---|
| One memory per message, 5 / 10 / 20 results | `t1_messages.py` | 43.3 / 44.3 / 42.0 out of 60 (one memory per day: 20.7) |
| Restore from a snapshot into an empty index | `t2_restore.py` | 1,000 of 1,000 memories; same results returned for 60 of 60 questions |
| Forget 5 memories | `t3_forget.py` | Gone from search, but all 5 come back after a rebuild or a restore from an older snapshot |

Every result is in [`results/`](results/). `scorecard.py` rebuilds [`scorecard.md`](scorecard.md) from those files.
`lh.py` is the shared helper; `extract_facts.py` was an attempt to store extracted facts instead of messages, not used in any result.

Run from this folder after `(cd ../lighthouse_node && npm install)`:

```bash
../.venv/bin/python t1_messages.py
../.venv/bin/python t2_restore.py
../.venv/bin/python t3_forget.py
../.venv/bin/python scorecard.py
```
