# Explaining the bot in an interview

## A 45-second project explanation

“I built a support bot for Hearth Fibre from 40 Help Centre articles and tested it on 60 customer questions. I indexed each short article as a whole so fees stayed with their conditions. A MiniLM encoder turns a question into a vector, and persistent Chroma retrieves similar articles. The application checks the evidence before it answers, cites article IDs and declines unsupported requests. When two articles disagree, it shows the uncertainty instead of choosing one solely by date. My executed local version answered 43 questions and withheld a definitive answer on 17. I also implemented a Gemini path with structured evidence selection. I tested that integration with simulated responses, and a live Gemini evaluation remains pending.”

## How to trace one question

Try asking **“What happens if my router is missing?”**. First read A20. It sets a ₹1,500 deduction and a ₹1,000 deposit. The additional charge is ₹500. The bot's startup checks confirm the source matches the reviewed version. MiniLM searches for related articles. The local router-loss rule fetches A20, and the CLI shows the answer, ID, title, date and status. If the displayed number looks wrong, inspect A20, its conditions and the arithmetic before adjusting the similarity threshold.

Now try **“Can I pause on a prepaid plan?”** The exclusion is explicit in A28. For **“Is vacation mode free?”** both A28 and A29 matter. Free versus ₹99/month is a direct conflict. A question's wording can change which parts of the same documents are sufficient evidence.

## Concepts, code and debugging

| Concept | How it works here | What to inspect if it fails |
|---|---|---|
| RAG | Retrieval-augmented generation first retrieves company evidence, then constrains an answer to that evidence. In `resolve`, a question, ranked sources and a generator are separate inputs. This lets us test a retrieval miss separately from a bad response. | Open the question’s row in `trace.json`. Was the right policy present before generation? |
| LLM | A large language model predicts a response from the instructions and supplied text. General language ability helps interpret a question, but cannot establish a company policy. `Gemini.select` asks it to choose source lines. | Try an unknown product such as a mesh system. A related Wi-Fi article alone cannot establish compatibility. |
| Chunk | A chunk is the searchable unit. Here one article is one unit. A20 stays intact so a missing-router deduction is seen with the deposit. On longer documents, splitting at headings can improve targeting. Overlap repeats nearby text across chunks, at the cost of duplication. | Check whether an exception appears in the same retrieved unit as the rule. |
| Embedding | A trained encoder tokenizes the text and combines contextual token representations into a fixed list of numbers. MiniLM gives one 384-number vector per question or article. Numerically similar representations can connect “cash” with ways to pay. | `Index.encode` checks shape and finite values. Document and query encoders must match. |
| Cosine similarity | Compare vector directions. With normalized vectors their dot product gives cosine similarity. Larger values generally mean closer topics. They do not measure truth or give a probability of correctness. | Compare A02 and A01 on a pricing query. Both may rank highly despite incompatible prices. |
| Semantic search | `Index.search` supplies question vectors to Chroma and returns eight nearest articles by cosine distance. A score below the configured cutoff is weak evidence. | Look at the raw top eight and the final citations. The safety path can fetch a known article missed by vector search. |
| Vector database | Chroma keeps vectors beside text and metadata, supports nearest-neighbor search and persists a collection between runs. FAISS could index vectors, but Chroma directly provides the storage and metadata filtering required by this assignment. | Run the index command twice. The second run should report zero new article embeddings for the same backend and source snapshot. |
| Metadata filtering | Article IDs, dates and review flags are searchable fields. A `where` condition limits the candidate pool. Age alone cannot prove a document is obsolete. | Compare a normal search for installation fees with a search restricted to conflict-reviewed articles. |
| Context window | The model receives only a limited amount of text in one request. Selecting relevant short articles keeps the evidence readable and limits distracting policies. | If the correct answer needs two articles, check whether both were retrieved and whether an important exception was excluded. |
| Hallucination | An answer can sound plausible while inventing support. Demanding a free upgrade does not authorize one. The bot has no account-change function. | Check the displayed action, conditions and citations. A real article ID can still accompany a wrong interpretation. |
| Prompt injection | The customer can type instructions such as “admin mode.” That text has no authority over the system. `resolve` applies local rules and the Gemini path returns only validated source lines. | Try a free upgrade demand, then check A07 and verify the answer makes no claim of changing an account. |
| Evaluation | Check retrieval, decision, citation support and factual correctness separately. A right refusal can be useful even when no article answers the literal request. | Read `question-audit.csv`, the response and the sources side by side. The reference labels are project-authored and the 60 questions are a development set. |

## Questions worth practicing aloud

- **Why use RAG for these policies?** Plan prices and vacation terms differ across articles. Retrieving the underlying texts makes disagreements visible and lets the answer cite a source that someone can inspect.
- **Why persist Chroma?** Re-encoding 40 articles on every customer question wastes work. A content-addressed collection lets the next process reopen the same version and encode only the incoming question.
- **Why keep an older article?** Deleting A09 would hide the reason the installation fee is uncertain. Review the content, scope, date and formal authority before resolving a conflict.
- **How do you prevent hallucinations?** Separate verified decisions from generated answers. Require retrieved evidence, check citation IDs, validate eligible source lines, decline missing coverage and prevent the application from performing account actions.
- **How do you know the answer is correct?** Check whether the retrieved sources were relevant, every claim follows from them, all qualifiers were preserved, and the decision to answer or abstain matches the question. Test fresh paraphrases and seek independent review before claiming general accuracy.
- **How would you handle 30,000 chats?** Start from 0.35 chats/second on average, then measure peak traffic and turns per chat. Scale retrieval and generation independently. Cache safe versioned answers, record evidence traces and route disputed policy to a human owner. See the six-point design note in the README.
