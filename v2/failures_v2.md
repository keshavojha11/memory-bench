# v2 failure review (done by Claude at Keshav's request, 2026-12-08; disclose this in the post)

Scope: all 720 scored answers (4 systems x 60 questions x 3 runs). 213 marked wrong.
Wrong per system: Baseline A 62, Baseline B 62 (incl. 4 blanks), Mem0 50, Supermemory 39.

## 1. Answer key: OK
Every expected answer is in v2/chat.jsonl as a planted line with clear wording (checked per failed question).
No key errors found. One data ambiguity: the line "My sister is looking after Luke while I'm in Crete" is dated
9 Aug, a day before the trip (10-17 Aug). It may explain Baseline B's one "9-17 August" answer (Q48).

## 2. Was anything scored wrong?
No answer marked wrong should be right (checked by hand). Two answers marked RIGHT are hedged with an extra
wrong item. They pass the keyword rule that was fixed before the run, so they stay right, but disclose them:
- Supermemory Q23, all 3 runs: "Bike, tube when it rains." (tube is out of date)
- Mem0 Q46, all 3 runs: "July 3-5 2026; August 9 2026." (9 Aug is not a visit)
Strict marking would give: Supermemory 46.0, Mem0 42.3, Baselines 39.3. Same ranking.
Kept strict as designed: "My sister" / "Andy's sister" for Q39 (the multi-hop asks for the name, Emma).

## 3. Whose fault (retrieval = right fact not retrieved; reasoning = fact retrieved, model still wrong)
Two ways to count, and they disagree, so both are reported (CORRECTED 2026-12-08; an earlier version used only the loose count
and wrongly said retrieval misses were similar across systems):
- Loose: the expected answer word appears anywhere in what the system retrieved. Over-counts "reasoning" when the word
  appears only in a friend's line (e.g. "Grace feeds her beagle"). Mem0 Q02/Q18 corrected by hand.
- Strict: every planted line the question depends on appears word for word in what was retrieved. Only meaningful for
  Baseline A (raw lines); vendor memories are rewritten, so strict can't be applied to them. Too strict for "now" questions
  (it also demands old lines).

| System | Wrong (of 180) | Reasoning, loose | Reasoning, strict | Blank |
|---|---|---|---|---|
| Baseline A | 62 | 26 | 11 | 0 |
| Baseline B | 62 | 58 (sees everything) | 58 | 4 |
| Mem0 | 50 | ~11 | n/a | 0 |
| Supermemory | 39 | 9 | n/a | 0 |

Finding: Baseline A loses on BOTH counts: it misses the right line more often (36-51 vs Supermemory's 30-36), and when it
has the line it still fails more often (11-26 vs 9). Clear examples of the second: Q06 retrieved "Thai green curry is my
favourite meal" -> "unknown"; Q49 retrieved "Booked a week in Crete, 10 to 17 August" -> "unknown" for 14 August.
Caveat: depends on the answering model (gpt-oss-20b, small). A stronger model might close part of the gap.

## 4. Mem0 put friends' news under Andy's name (memory error, not our data)
7 of the 210 distinct Mem0 memories that appeared in results turned a friend's line into a fact about "User".
The source lines DO name the friend, e.g.
- "Leo transitioned to a product marketing manager, reporting to a chief product officer."
  -> Mem0: "User transitioned to a product marketing manager role ... reporting to a chief product officer."
  -> Q20 "Who is Andy's manager now?": Mem0 answered "Chief Product Officer." (Olivia WAS retrieved, but this newer,
     wrong memory won, as the prompt says to trust the most recent.)
- "Nina moved into sales leadership ..." -> "User moved into sales leadership ..."
- Raj/Olly captaincies -> "User was selected/appointed captain of ..."
Q21 "Femi" (captain): Mem0 had the right memory ("User was appointed captain of the Rovers") but did not retrieve it
for this question, and retrieved friends' captain gossip instead (retrieval failure).

## 5. Questions everyone missed
Q03 job (all 4 systems, every run), Q36 Tom's club (nearly all), Q43 city on 26 June (all), Q34 Luke's city during the
conference (all). Multi-hop and "where on date X" are hard for every setup here.

## 6. Video/script claims checked
| Claim | Verdict |
|---|---|
| Short test: 27 / 26 / 25 | OK (results.csv: A 27, B 26, SM 26, Mem0 25) |
| "Basically a tie, that's what I predicted" | FIX: you predicted A 25, Mem0 22, SM 22, B 20, i.e. A wins clearly |
| "a dog, a job, a city, then kept changing them" | FIX: the job never changed (manager, dog food, city, drink, commute did) |
| 90 days, 1,000 messages, 60 questions, 3 runs | OK |
| 47 / 43 / 39 / 39 | OK (47.0, 43.3, 39.3, 39.3) |
| A: dog name -> friend's puppy gossip, "unknown" | OK, a true retrieval failure |
| B: "unknown" to how Andy gets to work | OK (all 3 runs); B had the line, so a reasoning failure |
| ~60x more text | OK (20,243 vs 341 tokens) |
| Mem0 "salmon", Andy switched to lamb | OK (all 3 runs); lamb not in any of Mem0's 10 memories |
| "picking the right memory is the hard part" | MOSTLY OK: Baseline A misses the right line more often; it also fails more when it has it |
