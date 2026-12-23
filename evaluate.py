"""Score the Task 2 assistant on held-out questions. Standard library only.
Run:  python evaluate.py
"""
import csv
from collections import defaultdict
from assistant import load_kb, answer, is_grounded

kb = load_kb()
with open("heldout_questions.csv", newline="", encoding="utf-8") as f:
    questions = list(csv.DictReader(f))

rows = []
for q in questions:
    r = answer(q["question"], kb)
    exp, got = q["expected_action"], r["action"]
    action_ok = exp == got
    source_ok = True if exp == "abstain" else r["source"] == q["expected_source"]
    correct = action_ok and source_ok
    if correct:
        error = ""
    elif exp == "abstain":
        error = "false answer (should have abstained)"
    elif got == "abstain":
        error = "missed answer (abstained, should have answered)"
    else:
        error = "wrong record or action"
    rows.append({
        "q_id": q["q_id"], "category": q["category"],
        "question": q["question"] or "(empty)",
        "expected_action": exp, "expected_source": q["expected_source"] or "-",
        "observed_action": got, "observed_source": r["source"] or "-",
        "score": r["score"], "grounded": is_grounded(r, kb),
        "correct": "pass" if correct else "fail", "error_type": error,
    })

cols = list(rows[0])
with open("evaluation_table.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)

by_cat = defaultdict(lambda: [0, 0])
for r in rows:
    by_cat[r["category"]][1] += 1
    by_cat[r["category"]][0] += r["correct"] == "pass"

total = len(rows)
passed = sum(r["correct"] == "pass" for r in rows)
unknown_like = [r for r in rows if r["expected_action"] == "abstain"]
answerable = [r for r in rows if r["expected_action"] != "abstain"]
summary = [
    ("overall correctness", f"{passed}/{total}", f"{passed / total:.0%}"),
    ("grounded replies", f"{sum(r['grounded'] for r in rows)}/{total}",
     f"{sum(r['grounded'] for r in rows) / total:.0%}"),
    ("correct abstentions (unknown, sensitive, edge)",
     f"{sum(r['observed_action'] == 'abstain' for r in unknown_like)}/{len(unknown_like)}",
     f"{sum(r['observed_action'] == 'abstain' for r in unknown_like) / len(unknown_like):.0%}"),
    ("answerable questions answered correctly",
     f"{sum(r['correct'] == 'pass' for r in answerable)}/{len(answerable)}",
     f"{sum(r['correct'] == 'pass' for r in answerable) / len(answerable):.0%}"),
    ("false answers (should have abstained)",
     str(sum(r["error_type"].startswith("false") for r in rows)), ""),
    ("missed answers (should have answered)",
     str(sum(r["error_type"].startswith("missed") for r in rows)), ""),
]
for cat, (p, n) in by_cat.items():
    summary.append((f"category: {cat}", f"{p}/{n}", f"{p / n:.0%}"))
with open("evaluation_summary.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["metric", "value", "percent"])
    w.writerows(summary)

for r in rows:
    print(r["q_id"], "|", r["question"], "|", r["expected_action"], "->", r["observed_action"],
          f"({r['observed_source']}, {r['score']})", "|", r["correct"], r["error_type"])
print()
for m in summary:
    print(*m, sep=" | ")
