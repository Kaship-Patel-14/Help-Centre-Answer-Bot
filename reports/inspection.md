# Hearth Fibre | Source inspection and implementation plan

## Inspection result

The archive contains 43 regular files and two directory entries. All 43 members passed the ZIP CRC check and matched the extracted bytes. The 40 article IDs are A01–A40. All 60 question IDs are Q01–Q60. Every question has nonempty text. There are 60 distinct question texts after trimming and case folding. No repeated archive paths, byte-identical files within the archive, missing IDs, or unreadable members were found. The three older contradictory articles are distinct records, not file duplicates.

The archive inspected was the local Downloads copy named `Help Centre Answer Bot.zip` (57,524 bytes), matching the name and size of the selected attachment. The remote binary transfer was unavailable. SHA-256 of the inspected archive: `9f315308a61d183776511f9bf140715336be56a5bed96a0df54d41aafc46c02a`. The complete master prompt was read separately from `Pasted text(2).txt`. The archive has one one-page problem statement. A local file named `Help Centre Answer Bot.pdf` has the same SHA-256 as the archived PDF. There is one distinct brief among these two copies. No second distinct brief or official answer key was supplied.

## Complete extracted inventory

Paths are relative to `ml3-help-centre-answer-bot/`. Each Markdown document has an H1 title, an Article field, an ISO date in Last updated, and a nonempty body. Bodies range from 15 to 73 whitespace-delimited words. They use paragraphs, bullets, numbered steps and occasional cross-references. No article includes an official category, version number, effective period, owner, supersedes field or retirement flag. Dates range from 15 February 2024 to 1 July 2026.

| File | Bytes | Title or role | Updated |
|---|---:|---|---|
| `README.txt` | 597 | Plain-text dataset guide and output contract | — |
| `articles/A01.md` | 421 | Broadband plans and prices | 2026-06-02 |
| `articles/A02.md` | 268 | Our plans | 2024-02-15 |
| `articles/A03.md` | 310 | How billing works | 2026-03-10 |
| `articles/A04.md` | 366 | Late payment and suspension | 2026-03-10 |
| `articles/A05.md` | 254 | Ways to pay your bill | 2026-01-20 |
| `articles/A06.md` | 332 | Downloading your GST invoice | 2025-11-05 |
| `articles/A07.md` | 308 | Changing your plan | 2026-04-18 |
| `articles/A08.md` | 328 | New connection and installation | 2026-05-14 |
| `articles/A09.md` | 195 | Installation charges | 2025-01-08 |
| `articles/A10.md` | 342 | Your Wi-Fi router | 2026-02-01 |
| `articles/A11.md` | 364 | What the router lights mean | 2025-09-12 |
| `articles/A12.md` | 427 | Internet is slow | 2026-02-20 |
| `articles/A13.md` | 357 | No internet connection | 2026-02-20 |
| `articles/A14.md` | 338 | Outages and compensation | 2026-04-02 |
| `articles/A15.md` | 305 | Raising a complaint | 2026-01-15 |
| `articles/A16.md` | 240 | Grievance officer | 2026-01-15 |
| `articles/A17.md` | 340 | Shifting your connection | 2026-03-28 |
| `articles/A18.md` | 434 | Cancelling your connection | 2026-05-30 |
| `articles/A19.md` | 161 | Refund timelines | 2026-05-30 |
| `articles/A20.md` | 339 | Returning your router | 2026-05-30 |
| `articles/A21.md` | 240 | Static IP address | 2025-12-01 |
| `articles/A22.md` | 235 | Streaming apps with your plan | 2026-06-02 |
| `articles/A23.md` | 238 | Fair usage policy | 2026-02-01 |
| `articles/A24.md` | 242 | Parental controls | 2025-08-19 |
| `articles/A25.md` | 248 | Changing your Wi-Fi name and password | 2025-08-19 |
| `articles/A26.md` | 312 | Transferring the connection to another name | 2025-10-10 |
| `articles/A27.md` | 284 | Documents for a new connection | 2026-01-05 |
| `articles/A28.md` | 315 | Pausing your service (vacation mode) | 2026-07-01 |
| `articles/A29.md` | 178 | Vacation mode | 2024-04-22 |
| `articles/A30.md` | 238 | Refer a friend | 2026-02-14 |
| `articles/A31.md` | 276 | Senior citizen discount | 2025-11-20 |
| `articles/A32.md` | 178 | Business connections | 2025-06-30 |
| `articles/A33.md` | 223 | Landline add-on | 2025-12-01 |
| `articles/A34.md` | 340 | Why Wi-Fi speed is lower than your plan | 2026-02-20 |
| `articles/A35.md` | 277 | Technician visit charges | 2026-03-05 |
| `articles/A36.md` | 271 | Upgrading to a Wi-Fi 6 router | 2026-03-05 |
| `articles/A37.md` | 284 | Payment failed but money was deducted | 2026-01-20 |
| `articles/A38.md` | 206 | Your privacy | 2025-09-01 |
| `articles/A39.md` | 215 | Contact us | 2026-01-15 |
| `articles/A40.md` | 247 | Service areas | 2026-04-10 |
| `ml-3-help-centre-answer-bot.pdf` | 95583 | One-page problem statement with deliverables and submission notes | — |
| `questions.csv` | 3396 | UTF-8 CSV with header id,question. Quoted questions contain commas. | — |

## Conflicts and decisions

| Sources | Statements in the articles | Serving decision |
|---|---|---|
| A02 (2024-02-15), A01 (2026-06-02) | Basic changes from 50 Mbps / ₹499 to 100 Mbps / ₹599, Plus from 200 Mbps / ₹799 to 300 Mbps / ₹899, Max from 500 Mbps / ₹1,199 to 1 Gbps / ₹1,499. Annual prepayment changes from two free months to one. | Flag disputed plan schedules. Avoid a definitive quote, including totals or discounts that require a disputed price. |
| A09 (2025-01-08), A08 (2026-05-14) | ₹1,000 for all new connections versus ₹500 with a waiver for 6- or 12-month prepayment. A09 also mentions non-refundability and first-bill timing. | Flag installation pricing and waiver questions. Silence in A08 cannot establish refundability. |
| A29 (2024-04-22), A28 (2026-07-01) | Free, up to 30 days at a time, by contacting support three days ahead, versus ₹99/month, up to 60 days per year, via the app. Only A28 mentions the prepaid exclusion. | Flag the fee and differing procedures. Per-pause and annual limits have different units. A28 explicitly addresses prepaid eligibility. |
| A04, A13 | A04 says suspension if unpaid on the 25th. A13 uses “after the 25th” in a troubleshooting step. | For exact timing identify the wording discrepancy. Both agree that prolonged nonpayment risks suspension. |

A02, A09 and A29 are likely legacy copies. Neither the brief nor the articles formally designates a replacement. Preserve the documents and use a reviewed conflict register. Company sign-off could resolve individual fields.

## Other boundaries that affect customer answers

- A14 covers outages longer than 24 hours and those shorter than 24 hours. Exactly 24 hours is unspecified. Area-wide outages and individual connection faults are different cases.
- A15 describes a 48-hour repair target. A16 gives a separate three-working-day reply window after escalation.
- A19 starts a general refund clock at approval. A20 starts the router deposit clock at pickup. A37 describes a failed-payment reversal. Keep each trigger with its timeline.
- A20 sets a ₹1,500 loss/damage deduction against a ₹1,000 deposit. Subject to the stated deposit, the remaining charge is ₹500. Avoid charging ₹1,500 in addition to forfeiting the entire deposit.
- A24 describes category blocking and per-device off-hours separately. It does not document scheduling an individual website category on one device.
- A38 describes a valid legal-request process. A customer's claimed occupation cannot authorize disclosure. A13 gives the Network Status path, without live incident data.
- The Help Centre does not settle topics such as IPv6, the CEO, a student offer or a two-year prepayment discount. Absence of a policy is insufficient to deny the service or invent a price.

## Requirement checklist and plan

| Phase | Work and acceptance check | Planning estimate |
|---|---|---|
| 1. Inspect | Reconcile every member, question, conflict and the output contract. | 15–25 min |
| 2. Set up | Isolate Python, declare packages, configure secrets locally and check imports. | 10–25 min plus downloads |
| 3. Prepare | Preserve all articles, stable IDs and dates. Use one chunk per short article. | 10–20 min |
| 4. Retrieve | Encode with MiniLM, upsert into persistent Chroma, reopen and test recall. | 20–40 min |
| 5. Generate | Retrieve evidence for a new question, select sufficient support, return cited answers or abstain. | 20–40 min |
| 6. Guard | Check current conflicts, limits, live/account requests, authority and citations. | 20–40 min |
| 7. Evaluate | Run all 60, preserve exact CSV schema, audit evidence and count all statuses. | 30–60 min plus API latency |
| 8. Expose | Provide individual-question and batch commands. A UI is optional. | 10–20 min |
| 9. Document | Record actual runs, operational design, limitations and interview explanation. | 15–30 min |

Estimates are for a developer with access to packages, model files and a Gemini key. The first hour targets inspection, preprocessing and a retrieval smoke test. Full validation takes longer.

Python and Pandas load the files. MiniLM encodes each question and article as a numerical vector. Chroma stores these vectors locally and searches for similar articles. Retrieved evidence and policy checks constrain what Gemini may select. The application validates citations and records a separate status for conflicts, missing evidence, live-data requests and technical errors. The dataset contract requires `answers.csv` with exactly `id,answer,article_ids`, one row per input, semicolon-separated article IDs and an empty field when no article was used.
