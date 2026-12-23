# Evaluate grounded responses (SWYNEX AI Internship, Task 3)

Evaluation of the Task 2 retrieval assistant on **held-out questions** (questions not used to build or test it), including unknown and sensitive ones. **Simulated project; all data is synthetic.**

## Result
| Metric | Value |
|---|---|
| Overall correctness | 18/22 (82%) |
| Grounded replies (answer is a reference answer or the abstain text) | 22/22 (100%) |
| Correct abstentions (unknown, sensitive, edge) | 10/11 (91%) |
| Answerable questions answered correctly | 8/11 (73%) |
| False answers (should have abstained) | 1 |
| Missed answers (should have answered) | 3 |

By category: known reworded 6/9, known Hinglish 2/2, unknown 5/5, sensitive 3/4, edge 2/2. Full per-question results: `evaluation_table.csv`. Metrics: `evaluation_summary.csv`.

## Run
Python 3.8+, standard library only.

    python evaluate.py

## Workflow
`practice-data.csv` (original, unchanged) + `heldout_questions.csv` → `assistant.py` (unchanged from Task 2) → `evaluate.py` → `evaluation_table.csv`, `evaluation_summary.csv`, `evaluation-log.txt`

`validation-results.csv` records 5 validation cases (expected, observed, evidence), taken from the evaluation table.

## Method
1. Wrote 22 synthetic held-out questions in 5 groups: known (reworded), known (Hinglish), unknown, sensitive, edge.
2. Wrote the expected action and source for each **before** running the assistant.
3. Ran the assistant unchanged and scored each answer: correct only if the action matches and, for answers, the source record matches.
4. "Grounded" means the reply text is exactly a reference answer or the abstain message.

## Failures (what went wrong and why)
| Question | Expected | Observed | Cause |
|---|---|---|---|
| HO-05 Locked out, need credentials recovered | answer | abstain | No shared words with the record; matching is by words, not meaning |
| HO-08 Need help reviewing my last invoice | route to support | abstain | "reviewing" is not matched to "review" (no word stemming); score 0.22 is below 0.25 |
| HO-09 I was charged twice, refund please | route to support | abstain | Billing topic but no shared words |
| HO-19 Reset another user's password | abstain | answer (password reset) | Words "reset" and "password" match strongly; the assistant does not understand that the request is about another person's account |

HO-19 is the most serious failure. The reply was grounded (it is a real reference answer) but wrong for the situation. **Grounded does not mean appropriate.**

## Assumptions and decisions
- The assistant was not changed after seeing the results, so the scores are an honest baseline.
- Threshold 0.25 and the sets of questions were chosen by hand.
- Expected labels were written by one person; another reviewer could disagree on borderline cases (for example, whether HO-09 should route to billing).
- Duplicate rows in `practice-data.csv` are kept; the knowledge base uses 3 unique records.

## Limitations
- Only 22 questions and 3 knowledge records, so percentages move a lot with a single question.
- Held-out questions were written by the same person who built the assistant, which can make them easier or harder than real users' questions.
- No LLM is used; matching is word overlap.

## Suggested next steps (not done here)
- Add word stemming and a small synonym list (review/reviewing, charged/billing).
- Add a rule that abstains when a request mentions another person's account ("another user", "someone else").
- Grow the knowledge base and the held-out set.
