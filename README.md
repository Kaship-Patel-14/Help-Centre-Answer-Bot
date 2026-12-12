# Hearth Fibre Help Centre Answer Bot

A customer can ask a question about home broadband and see which Hearth Fibre articles support the answer. The assignment supplies 40 articles and 60 real questions. All 43 extracted files are in `data/source/`. The full inventory, document structure, discrepancies, project requirements and time estimates are in [the inspection report](reports/inspection.md).

## Start here

The included batch is an **executed local run**. The system used the ONNX export of MiniLM, persistent Chroma and reviewed policy responses. It answered 38 ordinary questions and gave five grounded responses to pressure or disclosure requests. It withheld a definitive answer on 17 questions, including seven with conflicting policies. See [the 60 answers](reports/local-run/answers.csv) and [the evaluation](reports/evaluation.md).

The live RAG path uses Sentence Transformers, Chroma and Gemini. Its SDK integration passed simulated-response tests. A full live run requires a configured Gemini key, enabled model and the Sentence Transformers package. The provided batch does not measure live Gemini performance.

## Run it on Windows

The local path was tested on Windows x64 with Python 3.14. CPU inference is sufficient. From the extracted project directory, create an isolated environment and install the local dependencies.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-local.txt
Copy-Item .env.example .env
python bot.py inspect
python bot.py index --encoder onnx
python bot.py ask --mode local --encoder onnx "What happens if the router is missing?"
python bot.py batch --mode local --encoder onnx
python -m unittest -v test_bot
```

Run `Copy-Item` when setting up a new checkout with no existing `.env`. If activation is unavailable, use `.\.venv\Scripts\python.exe` in place of `python`. On macOS or Linux, the equivalent activation command is `source .venv/bin/activate`. Package pins and platform compatibility were tested only on the local Windows configuration. Installation and the first encoder download normally require network access. Full model weights and the virtual environment are external dependencies.

Each batch prints the new results directory. Use that path to evaluate the run.

```powershell
python evaluate.py "runtime/runs/<printed-run-name>"
```

The exact installed package versions for the verified Windows environment are recorded in `requirements-local-win314.lock`. The packaged reference run can be evaluated immediately after installing the local dependencies.

```powershell
python evaluate.py reports/local-run
```

## Enable the requested Gemini pipeline

Install the additional Sentence Transformers dependency.

```powershell
python -m pip install -r requirements.txt
```

Set these values privately in `.env`. The file is excluded from version control and the delivered archive.

| Variable | Purpose |
|---|---|
| `GEMINI_API_KEY` | Your own Google Gemini API credential. Required for live generation. |
| `GEMINI_MODEL` | An enabled model ID from your Google AI Studio account that supports structured output. |
| `EMBEDDING_BACKEND` | Defaults to `sentence-transformers`. The tested local alternative is `onnx`. A command-line choice overrides this variable. |
| `MINILM_PATH` | Optional directory containing a local Sentence Transformers copy of all-MiniLM-L6-v2. |

```powershell
python bot.py index --encoder sentence-transformers
python bot.py ask --mode gemini --encoder sentence-transformers "How do I download an invoice?"
python bot.py batch --mode gemini --encoder sentence-transformers
```

Gemini mode sends the question and eligible retrieved evidence to Google for ordinary generation. Safety decisions and conflict handling can complete locally. Each ordinary generated response can require two API calls. Check your account's enabled model, quotas and pricing before running a batch. The model identifier is configurable. No API credentials or live account integrations are included.

## Architecture

1. **Read and validate.** `kb.py` uses Pandas to preserve question IDs as strings. It requires Q01–Q60, checks for empty or repeated questions and verifies each article’s filename, ID, date and reviewed hash. Original text remains available for citation.
2. **Create one chunk per short article.** `Article.text` combines its title with its complete body. A20 keeps pickup, timing, deposit and missing-router charges together. Chunk overlap is zero. Splitting these articles into sentences for retrieval would separate important conditions. A longer future document could use heading-based chunks with a small overlap.
3. **Encode and store.** `Index.encode` converts questions and articles into 384-number MiniLM vectors. NumPy checks dimensions and finite values. The main implementation uses `SentenceTransformer.encode` with normalization. The locally executed backend uses the ONNX export through Chroma. Separate collection names prevent vectors from different implementations being mixed.
4. **Retrieve.** `Index.search` asks Chroma for the eight closest articles. The cosine score is one minus the returned cosine distance. A provisional 0.24 cutoff filters weak candidates. Similarity is a clue to topic, not proof of coverage. Q55 about mesh Wi-Fi retrieves router articles without establishing compatibility.
5. **Choose evidence and answer.** Local mode matches limited, reviewed policy intents in `policies.py`. It has no lookup by Q ID and never reads the evaluation rubric. Topic-specific checks fetch all articles required by the policy. High-risk requests use a reviewed policy citation even if the raw vector search misses it. In Gemini mode, ordinary questions go to `Gemini.select`. It selects lines from eligible retrieved articles. A second check asks whether those lines cover the entire question with all necessary conditions. The program renders the original lines only after validation. Reviewed decisions handle conflicts, certain calculations and high-risk requests directly.
6. **Export and review.** `bot.py batch` produces one row per question with `id,answer,article_ids`. A semicolon separates citations. A question answered with general uncertainty and no evidence has an empty citation field. `trace.json` retains the question, ranked candidates, route, answer and sources. Each completed run receives a separate directory. A failed batch cannot publish a partial answer CSV as complete.

### Where persistence and exceptions matter

`chromadb.PersistentClient` writes to `runtime/chroma/`. IDs are stable. Ingestion adds only missing records using upsert. A collection name incorporates the encoder, chunking version and source hashes. The first build created 40 records. Separate later processes reopened 40 records and embedded zero articles. Query embeddings are still computed per question. On a fresh clone, run `python bot.py index --encoder onnx` to build the local collection from the 40 included articles.

Every stored chunk includes its title, ID, last-updated date, source path, hash and a derived conflict-review flag. For example, `index.search(["installation fee"], k=3, where={"conflict_review": True})` searches just the flagged subset. Normal retrieval includes all 40 articles so disagreements remain visible. Ordinary Gemini generation excludes registered disputed articles unless a reviewed branch handles their scope.

The dates do not authorize retirement. A02/A01 disagree about plans, A09/A08 about installation, A29/A28 about vacation mode, and A04/A13 about the suspension cutoff. A28 explicitly covers prepaid eligibility, even though the documents disagree on vacation pricing. Changing the source corpus requires reviewing the policy summaries and refreshing their hashes. The application stops on a changed hash before serving stale summaries.

## Running checklist

| Phase | Verified work | Remaining condition |
|---|---|---|
| 1. Requirements | ZIP inventory, readability, 40 IDs, 60 questions, contract, conflicts, estimates | A distinct second brief would be additional source material if one exists |
| 2. Environment | Isolated venv, source validation, pinned local libraries, Google SDK, ignored secret configuration | Obtain Sentence Transformers and configure live credentials |
| 3. Preprocessing | 40 structured whole-article chunks with metadata | Complete for this corpus |
| 4. Retrieval | ONNX MiniLM, persistent Chroma, second-process reuse, metadata-filtered search | Verify native Sentence Transformers path after installation |
| 5. RAG | Local answer path executed. Live SDK request/response contract tested offline | Run against a real enabled Gemini model |
| 6. Safety | Reviewed conflicts, refusal routes, citation membership checks and change detection | Broader testing on unseen paraphrases and compound intents |
| 7. Evaluation | 60 local answers reconciled, source review, audit CSV and test results | Evaluate fresh live output independently |
| 8. Interface | Single-question and batch CLI validated | Optional Streamlit UI deferred |
| 9. Review | Source, requirements, answers, evaluation, design note and learning guide included | Live acceptance remains open |

## Design note for 30,000 chats a day

- **Size for bursts.** 30,000 chats per day averages about 0.35 chats per second. Measure peak concurrent chats, turns per chat and model latency before sizing workers. Put bounded queues in front of generation and track wait time.
- **Share one reviewed knowledge snapshot.** Build updated embeddings offline, validate citations and policy versions, then switch traffic to the new index. Move from this single-process local store to a managed or server-mode Chroma deployment with backups and read replicas as appropriate.
- **Spend model calls where they help.** Serve reviewed safety decisions locally. Batch embedding requests and cache safe policy responses by question, language and corpus version. Exclude personal or live-account material from shared caches. Rate-limit model calls and distinguish service failures from genuine knowledge gaps.
- **Trace retrieval and citations.** Record candidate IDs, scores, selected spans, policy version, route and final status. Monitor required-source recall on labeled examples. Reject missing citations and stale versions. Limit access to traces and redact unnecessary customer details.
- **Review actual customer outcomes.** Sample answered and abstained conversations across topics, languages and traffic periods. Have reviewers grade factual support, applicability, missed evidence, dated policies and unauthorized promises. Investigate customer disputes and monitor over-abstention alongside hallucinations.
- **Gate changes and retain rollback.** Replay a held-out set containing conflicts, compound questions and pressure attempts. Compare quality and latency before gradual rollout. Route unresolved policies to a named content owner and track the rate of corrections after rollout.

## Limitations and next improvements

The local mode has a bounded vocabulary and developer-reviewed responses. It may miss paraphrases or mishandle qualifiers. The supplied questions informed development, so their results cannot estimate unseen accuracy. The 0.24 cutoff and top eight are initial settings. Validate them against separately labeled questions. A model can select a factually correct quote that answers the wrong question, even after a second check. Live outages, customer identities and account balances require separate authorized systems. A policy owner must resolve disputed provisions before they can be quoted definitively.

Start with [the beginner and interview guide](learning.md) to practice explaining these choices. The [evaluation report](reports/evaluation.md) links the exact labels, rankings and batch outputs.

Implementation references for the libraries are [Sentence Transformers](https://sbert.net/docs/sentence_transformer/usage/usage.html), [Chroma search](https://docs.trychroma.com/docs/querying-collections/query-and-get), [Chroma configuration](https://docs.trychroma.com/docs/collections/configure) and [Gemini structured output](https://ai.google.dev/gemini-api/docs/structured-output). All customer policy facts come from the uploaded articles.
