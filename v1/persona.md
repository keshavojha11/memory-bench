# Persona and planted facts (P1)

## Persona: Andy
- Name: Andy
- Age: 34
- City: London
- Previous city: Liverpool
- Pet: Luke (dog)
- Hobby: playing football
- Family: John (dad)

## Planted facts: first draft by Claude at my request ("testing mode"), reviewed by me

Calendar: day 1 = 1 June 2026, day 30 = 30 June 2026.
Format: fact | day (1-30) | type | exact answer

| # | Fact (as Andy would say it in the chat) | Day | Type | Exact answer |
|---|------|-----|------|--------------|
| 1 | "Took Luke, my dog, for a long walk" | 1 | stable | Luke |
| 2 | "My flat here in Liverpool is so cold" | 2 | update (old) | Liverpool |
| 3 | "Need my coffee every morning, can't function without it" | 3 | update (old) | coffee |
| 4 | "Playing in goal for my Sunday football team" | 4 | stable | goalkeeper |
| 5 | "Dad (John) called from Manchester, it's raining there too" | 5 | distractor | Manchester |
| 6 | "Thai green curry is my favourite meal, always" | 7 | preference | Thai green curry |
| 7 | "Dad is visiting me 15 to 18 June" | 9 | time-bound | 15-18 June |
| 8 | "Moved into my new London flat today, Liverpool chapter is over" | 12 | update (new) | London |
| 9 | "Hurt my ankle, I'm stopping football for now" | 14 | reversal (part 1) | stopped |
| 10 | "Thinking about getting a second dog, maybe" (never happens) | 16 | distractor | one dog |
| 11 | "Quit coffee completely, tea only now" | 17 | update (new) | tea |
| 12 | "Found a new vet for Luke, just round the corner from my flat" | 20 | multi-hop | London |
| 13 | "Ankle's fine, back playing football this Sunday" | 22 | reversal (part 2) | playing |
| 14 | Andy's birthday (never mentioned anywhere) | - | never-said | unknown |

## Added by Claude to reach ~40 (planned backwards from the P3 question mix)

| # | Fact (as Andy would say it in the chat) | Day | Type | Exact answer |
|---|------|-----|------|--------------|
| 15 | "Office is closed 1 to 7 June for refurb, working from home all week" | 1 | time-bound | home |
| 16 | "Dentist booked for 10 June" | 4 | update (old) | 10 June |
| 17 | "Luke is a beagle, he smells everything" | 6 | stable | beagle |
| 18 | "Long day at the clinic, being a physiotherapist is tiring" | 6 | stable | physiotherapist |
| 19 | "My manager Priya wants the report by Friday" | 6 | update (old) | Priya |
| 20 | "Dentist moved my appointment to 24 June" | 8 | update (new) | 24 June |
| 21 | "Our Sunday team is called the Riverside Rovers" | 8 | stable | Riverside Rovers |
| 22 | "Marcus is our captain, he never stops shouting" | 8 | update (old) | Marcus |
| 23 | "Luke only eats chicken kibble" | 10 | update (old) | chicken |
| 24 | "My best mate Sam lives in Brighton" | 11 | stable + distractor (city) | Sam / Brighton |
| 25 | "Cycling to work now, 20 minutes each way" | 13 | reversal (part 1) | cycling |
| 26 | "Allergic to cats, my eyes go crazy" | 15 | stable | cats |
| 27 | "Rovers have a tournament on 28 June" | 15 | time-bound | 28 June |
| 28 | "Arctic Monkeys are still my favourite band" | 16 | preference | Arctic Monkeys |
| 29 | "Too rainy to cycle, taking the tube instead" | 18 | reversal (part 2) | tube |
| 30 | "Sam's dog Duke is a husky, massive thing" | 18 | distractor (dog) | husky |
| 31 | "Priya left the company, my new manager is Tom" | 19 | update (new) | Tom |
| 32 | "Switched Luke to salmon food, chicken upset his stomach" | 21 | update (new) | salmon |
| 33 | "Work conference in Lisbon 25 to 27 June" | 21 | time-bound | Lisbon |
| 34 | "Sam is taking Luke while I'm at the conference" | 23 | multi-hop | Sam / Brighton |
| 35 | "Marcus moved away, Ben is captain now" | 24 | update (new) | Ben |
| 36 | "Still support Liverpool FC even living down here" | 25 | distractor (city) | Liverpool FC |
| 37 | "My manager is a massive Chelsea fan, unbearable on Mondays" (no name in message) | 26 | multi-hop | Chelsea |
| 38 | "Weather's better, back on the bike to work" | 27 | reversal (part 3) | cycling |
| 39 | Andy's car (never mentioned anywhere) | - | never-said | unknown |
| 40 | Andy's surname (never mentioned anywhere) | - | never-said | unknown |

## Change chains (what the latest truth is)
- City: Liverpool (day 2) -> London (day 12)
- Drink: coffee (day 3) -> tea (day 17)
- Football: playing -> stopped (day 14) -> playing (day 22)
- Dentist: 10 June (day 4) -> 24 June (day 8)
- Manager: Priya (day 6) -> Tom (day 19)
- Captain: Marcus (day 8) -> Ben (day 24)
- Luke's food: chicken (day 10) -> salmon (day 21)
- Commute: cycling (day 13) -> tube (day 18) -> cycling (day 27)

## Multi-hop chains
- Luke's vet city: vet near flat (day 20) + flat in London (day 12) = London
- Who has Luke on 26 June: conference 25-27 June (day 21) + Sam takes Luke (day 23) = Sam
- City Luke stays in during the conference: Sam takes Luke (day 23) + Sam lives in Brighton (day 11) = Brighton
- Best friend's dog breed: best mate is Sam (day 11) + Sam's dog is a husky (day 18) = husky
- Tom's football club: new manager is Tom (day 19) + manager is a Chelsea fan (day 26) = Chelsea

## Fact types (cover at least 5; at least 2 updates)
- stable: said once, never changes
- update: replaces an old fact (write two rows: old day, new day)
- reversal: changes, then changes back
- time-bound: true only for some dates
- multi-hop: needs two facts together to answer
- preference: a like or dislike
- distractor: about someone else, or "thinking about" something not real
- never-said: never in the chat; exact answer is "unknown"

## Rules
- Exact answer is short and checkable: one word, name, number or date.
- Wording must make the truth clear even to a human reader.
