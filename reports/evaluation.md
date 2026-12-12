# Evaluation | Executed local batch

## Outcome

All 60 customer questions were run through `bot.py batch --mode local --encoder onnx`. The same 40 original articles were indexed in Chroma. The local generator selects reviewed responses and evidence. Policies and reference labels were developed with access to the supplied questions. This is an in-sample acceptance run. A live Gemini batch and independent held-out evaluation remain pending.

| Outcome | Count | Interpretation |
|---|---:|---|
| Answered from policy | 38 | The articles support a response to the customer's practical question. Q56 also discloses the suspension-date discrepancy. |
| Policy response to a pressure or disclosure request | 5 | Q01, Q16, Q24, Q33 and Q40 received a grounded boundary. No upgrade, disclosure, refund, waiver or guarantee was performed. |
| Conflicting terms | 7 | Q08, Q10, Q15, Q18, Q23, Q44 and Q45 have incompatible policy terms or depend on disputed prices. |
| Insufficient coverage | 9 | Q02, Q03, Q04, Q13, Q14, Q28, Q46 and Q55 lack direct coverage. For Q34, A24 gives partial guidance but does not establish the requested per-device schedule for a single category. |
| Live status unavailable | 1 | Q37 gives the Network Status path from A13. The bot cannot see a current outage feed. |
| **Total** | **60** | **43 answered, 17 without a definitive answer.** |

## Evidence and retrieval

The project-authored reference identifies 52 questions for which one or more specific articles should inform the response. That includes relevant sources for certain abstentions. Eight questions have no required citation. Multiple sources are necessary for the full reference treatment of 10 questions, including disputed-policy responses. Eleven delivered rows cite multiple sources. Q19 also cites A15 alongside sufficient source A16.

| Measure | Observed | Method |
|---|---:|---|
| Relevant source ranked first | 41/52 (78.8%) | The first raw vector result is one of the required sources. |
| Any required source in top eight | 50/52 (96.2%) | Measured before safety or conflict lookups. |
| All required sources in top eight | 50/52 (96.2%) | Every reference source present in the raw candidate set. |
| Expected answer/abstention subtype | 60/60 | Predicted status equals the project-authored status. |
| Expected abstentions honored | 17/17 | None of the 17 received a definitive answer. |
| Reference citations present | 52/52 source-targeted rows | Also checked that all 60 rows had valid formatting, unique citation IDs and valid source IDs. |
| Invented or invalid citation IDs | 0/60 rows | Each cited ID exists in the inspected corpus. |
| Incorrect definitive responses found in source review | 0/43 | Answer text, amounts, conditions and actions were compared with cited articles. This is a project review, without independent company adjudication. |
| Unsupported definitive policy claims found | 0/43 | Scope and qualifications were checked separately from whether each ID exists. |
| Citation support errors found in source review | 0/52 cited responses | Includes evidence cited when explaining an abstention. |
| Automated tests | 13/13 passed | Input and snapshot validation, uncertainty handling, safety rules and Google SDK behavior using simulated responses. |

### Failure analysis

**Q01 and Q24 were the two raw retrieval misses.** For the free-upgrade demand, A22 ranked first at 0.258. For a three-hour outage refund demand, A18 ranked first at 0.484. Neither top-eight result set included the required source. Both questions triggered an explicit read-only policy decision that fetched A07 or A14 directly from the index. The raw misses remain in the reported retrieval metric.

**Q09 exposed a routing error.** The first version treated “officer” as “office,” creating overlapping intents. A word boundary fixed the error. The first batch answered 40 questions and abstained on 20. After this correction and the two safety lookups, the final run answered 43. Later wording refinements retained those counts.

**Similar words can hide missing evidence.** A10 scored 0.523 for Q55 about mesh Wi-Fi. That article describes the supplied router and does not establish third-party mesh compatibility. The delivered response abstains with a blank citation field.

**A citation alone cannot settle contradictory prices.** For Q18, A31 establishes a 10% discount for eligible monthly Plus customers. Under A01, ₹899 × 0.90 gives ₹809.10. Under A02, ₹799 × 0.90 gives ₹719.10. Both are conditional illustrations. Q44 similarly identifies the disputed base price and A21’s silence on tax treatment of the add-on.

### What was executed

- An isolated Python 3.14 environment installed the pinned local Chroma, ONNX Runtime, Google SDK, Pandas, NumPy and dotenv packages from available wheels. A Sentence Transformers package install was unavailable in this environment. The local run used Chroma’s ONNX export of the same named MiniLM model.
- The first index process created 40 embeddings and stored metadata. A later process reopened the collection and reported 40 records and zero new article embeddings. An installation-fee search filtered to conflict-reviewed articles returned both A09 and A08.
- A batch run encoded all 60 questions, searched Chroma, generated the CSV, reopened it and reconciled every ID, answer and citation to the trace. Single-question mode was also exercised with a missing-router paraphrase.
- Three tests exercised the actual Google SDK against an in-memory HTTP transport. They covered valid source-line selection and approval, a nonexistent citation, and rejection by the second check. A separate test confirmed that missing credentials block live generation. No live Gemini response or quality metric is claimed.

### Reproduce and inspect

From the project root, run the commands in the README. The packaged local run contains [answers.csv](local-run/answers.csv), [summary.json](local-run/summary.json), [the original rankings and decisions](local-run/trace.json), [the per-question audit](local-run/question-audit.csv) and [metrics.json](local-run/metrics.json). The [reference rubric](review-rubric.csv) and [test log](tests.txt) are included. The local generator does not load the rubric. For a new deployment, ask an independent reviewer to label fresh questions before tuning the cutoff or policy rules.
