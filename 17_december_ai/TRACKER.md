# NeroAI review lab · December 2026 – April 2027

**Lab question** — Can I build a reviewer that remembers the right preference, finds the right code, catches a real bug and explains a failure with evidence?

Use small standalone experiments first. Aim for a repeatable reviewer comparison and one engineering decision per topic by **Jan 12, 2027**. Integrate into NeroAI only when the evidence warrants it.

**Next · Dec 22** — BM25 versus the verified dense baseline. The Dec 21 Q09 analysis is documented below. All dates are flexible targets in IST. Only the progress log records study.

| Original plan | Revised plan |
| --- | --- |
| Dec 18 dense, Dec 19–21 BM25 through reranking | Dec 21 close dense, Dec 22–24 BM25 → fusion → reranking |
| Dec 22 dataset | Dec 28 manual scoring, Dec 29 dataset, Dec 30 Python runner |
| Dec 23–25 comparison, grading and improvement | Jan 1–3 in order |
| Dec 26–29 tracing through optimization | Jan 5–8 in order |
| Dec 30 holdout and memory, Dec 31 demo | Jan 10 memory regression, Jan 11 holdout, Jan 12 demo and decision |

**Protected dates** — Dec 19 and 20 were personal project days. Dec 25–27 are completely off. No study or catch-up on any of these dates. Dec 31 is light reflection only. Jan 4 and 9 are buffers or rest. If a prerequisite slips, move its dependents together to the next available sessions. Keep protected dates and reflection fixed.

## Where to start

| Existing practice | What to prove next |
| --- | --- |
| [Mem0, Qdrant and Neo4j](../11_memory/memory.py), [LangGraph checkpoints](../08_langgraph_part_2/checkpointer.py) and [SQLite sessions](../16_multi-agents/handoff_agent.py) | A session can resume without leaking another user's data. A saved preference can change, expire or be deleted. |
| [Vector search](../05_RAG/02_chat_openai.py), query translation notes and [queued retrieval](../06_advance_RAG/queue_RQ/worker.py) | Compare exact identifiers and paraphrases on the same labeled queries. Check repo boundaries before ranking. |
| [PR guardrail](../15_openai/guardrails/pr_review.py), structured outputs and human approval practice | Measure actual review quality separately from whether the request was routed to the reviewer. |
| [Manager, tool calls and token usage](../16_multi-agents/manager_agent.py), handoffs, timing and an initial tracing hook | Connect one result to its memory read, search, model call and retries. Find a slow or incorrect step from the trace. |

Multi-agent is already covered in your Notion notes. A useful warm-up is to explain who owns the final response when a manager calls a tool versus when it hands off. Keep one reviewer for the experiment unless a measured failure justifies adding another agent.

## Nightly routine · IST

| Time | Focus | Task complete (bool) |
| --- | --- | --- |
| 8:30–9:00 PM | Recall yesterday's failure from memory. Read one targeted section and predict tonight's result. | false |
| 9:00–10:20 PM | First check-in. Build one change in the practice lab and keep the inputs fixed. | false |
| 10:20–10:30 PM | Break. | false |
| 10:30–11:00 PM | Run the test, try a counterexample and record the observed result. | false |
| 11:00–11:15 PM | Write a short takeaway in Notion. Include the rule, a failure, the evidence and what you would change. | false |
| 11:15–11:30 PM | Second check-in. Log actual minutes, result and blocker. At the end of a topic, answer interview questions one at a time. | false |

**Understand → Predict → Implement → Evaluate → Explain** applies across sessions for every major topic. Use the timetable as a ceiling. Pick one concept and one focused experiment per session.

1. Define the problem and a real use case. Sketch the architecture, data flow and algorithm.
2. Work a tiny example by hand. Predict the result and a failure before running it.
3. Implement the smallest standalone example. Keep an alternative or baseline for comparison.
4. Measure the outcome, debug a counterexample and record limitations.
5. Explain why it worked, when to choose the alternative and what it costs. Use the three interview prompts below and write the short Notion summary. Split long topics across sessions.

**Busy night** — Spend 20 minutes on one failing case and a Notion takeaway. Record partial progress. Resume the failed experiment first next time and drop optional work before adding hours.

## Experiments

Use [practice.json](practice.json). Its eight memory scenarios are independent. Reset state between them. Index only the documents for search. Use only the input field from a review case. The assisted variant can also see retrieved documents. Keep expected answers outside prompts and indexes. A local stub can check storage, ranking logic or trace wiring. Label stub results clearly and leave model quality unmeasured until a real review is scored.

### Memory · December 14–17

Read [thread state and long-term memory](https://docs.langchain.com/oss/python/concepts/memory). Start with the fixed user in memory.py and the fixed session in handoff_agent.py. Change IDs in an isolated copy.

| Dec | Build | Evidence to keep |
| --- | --- | --- |
| 14 | Separate a one-PR instruction from a saved preference. Resume T1 and open T2. | M1–M2 expected and actual reads, before and after restart. |
| 15 | Scope durable reads and writes by user and repo. Store the preference key, source and version. | M3–M4 return zero out-of-scope records before constructing the prompt. |
| 16 | Handle conflicting preferences, duplicate events and delete propagation. | M5–M6 show one active value after retry and none after deletion, including cached reads. |
| 17 | Use a fake clock for expiry. Reject memory writes from a PR comment. Replay all eight cases. | M7–M8 plus total passed out of eight and a regression test. Explain any failure in the memory interview. |

User confirmed the Dec 16–17 tasks and Notion notes are complete for the [M5–M6 checks](../18_memoery/03_conflict_duplicate_deleted.py) and [M7–M8 demos](../18_memoery/04_memory_write_policy.py). Individual outcomes and the combined pass count were not reported. Keep the Jan 10 regression replay.

### Search · December 21–24

**Dec 18 evidence reviewed Dec 21** — [Indexing](../19_search/indexing.py) embeds symbol and text. [Retrieval](../19_search/retrivel.py) filters by repo. The [runner](../19_search/evaluate.py) saved [12 results](../19_search/dense_results.json) with ranks and latency. Rechecking those records against practice.json gives symbols 6/6, meanings 5/6, Hit@3 11/12, MRR@3 0.875 and zero wrong-repo IDs. Q09 returned S02, S01, S04 instead of S06. Q12 ranked second. The [Notion takeaway](https://app.notion.com/p/43a48539f60680ac9721e3aeb711eb78) explains dense retrieval and isolation. Its pending evaluation and isolation entries are superseded for these 12 queries by the saved results.

**Q09 analysis added Dec 22** - The model embeds "products selected before the shopper logs in" and compares that vector with symbol-and-rule vectors by cosine similarity within shop. S06 describes combining guest and saved baskets after sign-in. The query emphasizes products before login and omits merging, which may have weakened the match to S06. Only the top three IDs were saved, so the exact cause and S06 rank are unknown. To test this hypothesis separately, compare the original with "How are guest and saved carts combined after sign-in?" using the same model and filter. Keep Q09 unchanged for the baseline.

Read [Qdrant hybrid queries and reciprocal rank fusion](https://qdrant.tech/documentation/search/hybrid-queries/). Work on code and rule retrieval for NeroAI. The corpus has 12 shop records and two deliberately confusing billing records.

| Dec | Build | Evidence to keep |
| --- | --- | --- |
| 21 | Original Dec 18 objective — Index symbol and rule text with repo metadata. Filter by repo. Run dense search on Q01–Q12. | Save the top three IDs per query, target position, latency and any wrong-repo IDs. Use the saved run to trace Q09 from embedding to ranking, distinguish observations from hypotheses and document one possible cause. |
| 22 | Add BM25. Try the raw symbol and split snake_case tokens. Compare to dense retrieval on identical queries. | Report symbol and meaning hits separately, each out of six. Inspect the largest rank change or a tie. |
| 23 | Merge the two ranked lists using reciprocal rank fusion. Deduplicate by document ID and keep identical filters. | Request at least five candidates per method for the next session. Work one query by hand, check it against code and compare first relevant ranks across all three methods. |
| 24 | Rerank five candidates with a simple exact-symbol boost or a reranker. Compare with fusion alone. | Report Hit@3, MRR@3 and latency. Keep the simplest method that works and defend it in the search interview. |

With one expected ID per query, **Hit@3** is the fraction of queries with that ID in the first three results. **MRR@3** averages 1 divided by its one-based rank, using zero for a miss. Keep the denominator at 12 and list the two six-query groups separately. Any billing result for a shop query is an isolation failure. This small tuning set can guide a choice, but cannot establish performance on unseen repositories.

### Evals · December 28 – January 3

Read [offline datasets, evaluators and online feedback](https://docs.langchain.com/langsmith/evaluation-concepts). In the existing guardrail demo, the final assignment changes the input to `hi`. Give the test runner each actual review request and record routing failures separately.

**Stage 1 · Manual evaluation.** Treat the expected label and reason as ground truth for this exercise. Before automation, use a rubric with separate checks for the label, explanation and supporting evidence.

| Date | Build | Evidence to keep |
| --- | --- | --- |
| Dec 28 | Hand-score hypothetical predictions for D01–D03. Try a rejection separately. | Mark TP, FP, FN or TN and calculate precision, recall and coverage by hand. Example predictions buggy, buggy, clean give 1 TP, 1 FP, 1 FN, 0 TN, precision and recall 1/2, coverage 3/3. Diagnose the missed boundary. These are illustrative predictions. |
| Dec 29 | Expand D01–D03 to 12 development cases, six buggy and six clean. Set aside eight different cases, four of each, for Jan 11. | Versioned IDs, inputs, labels and reasons. Split by change pattern to avoid near duplicates. Freeze the holdout. If authoring 17 new cases takes longer, finish the split in January and delay the runner and dependent sessions. |

**Stage 2 · Deterministic checks.** Start with plain Python and the existing SDK. Only after understanding the scores, optionally reproduce them in [DeepEval](https://deepeval.com/docs/introduction) or [LangSmith](https://github.com/langchain-ai/docs/blob/main/src/langsmith/evaluation-quickstart.mdx). Keep labels in the scorer. Pass only the input and, for the assisted variant, retrieved documents. Save model name, settings, data and prompt versions, cost when available and failures.

| Date | Build | Evidence to keep |
| --- | --- | --- |
| Dec 30 | Build a Python scorer against fixed development fixtures. Validate structured output, boolean bug, reason and required evidence IDs against retrieved repo documents. | Assert expected counts from the hand example, reject malformed output and invented IDs, and replay as regression tests. Check semantic support by hand. |
| Dec 31 | Light revision only. Recall one failure, reflect on December and plan January. | No new implementation or catch-up. |
| Jan 1 | Run one real LLM reviewer on all 12 development cases with the diff only and then with retrieved evidence. Keep model, settings and output format fixed. | For each run record predicted bug, reason and evidence ID when needed. Count TP, FP, FN, TN and invalid or rejected reviews separately. |

**Stage 3 · Human grading and optional LLM judge.** Use a judge for qualitative explanations when rules alone cannot assess them. Freeze human grades first. Hide variant identity, give a separate model the rubric and reference material, and request a verdict with supporting quotes. Check order or verbosity bias and inconsistent repeat grades. Investigate disagreements against the source. Leave judge agreement blank if skipped.

| Date | Build | Evidence to keep |
| --- | --- | --- |
| Jan 2 | Hand-grade six responses for a correct explanation and supporting evidence. Compare with a blind model judge if available. | Keep agreement out of six, one disagreement or ambiguous case and a revised grading rule. A second manual pass is a fallback, never a model-judge result. |
| Jan 3 | Change one prompt or retrieval setting. Repeat both versions on the same development examples. | Record fixes, new failures, repeat-run variation and the release rule before seeing the holdout. Defend false-alarm versus missed-bug costs. |

A positive prediction flags a bug. TP and FP are correct and incorrect flags. FN is a missed bug and TN is a correctly cleared change.

**Precision** = TP / (TP + FP). **Recall** = TP / (TP + FN). Report an undefined ratio as N/A. Record coverage as valid reviews divided by all requests. A rejected or invalid review stays visible as a failed end-to-end case. A correct bug label with the wrong explanation still fails the explanation check.

### Tracing · January 5–8

Read [traces and spans](https://opentelemetry.io/docs/concepts/signals/traces/) and [Python instrumentation](https://opentelemetry.io/docs/languages/python/instrumentation/). A local console exporter is enough.

| Jan | Build | Evidence to keep |
| --- | --- | --- |
| 5 | Give each review a root span and children for memory, search, generation and validation. | One trace tree and its case ID. Check parent IDs, durations and status. |
| 6 | Link evaluation case IDs to traces. Capture version, result IDs, token counts when available and timings. | Two comparable runs and a check that a synthetic private marker, raw diff and prompt never appear in the export. |
| 7 | Inject a slow lookup and a timeout. Limit retries, record each attempt and check for duplicate memory writes. | One failure trace, first slow span, retry count, final outcome and a single durable write at most. |
| 8 | Fix one cause. Replay the same workload at least 20 times per version. | Compare median and p95 latency, error count and quality on matched inputs. Explain the slow path in the tracing interview. |

Use the same machine, workload and warm-up policy. For nearest-rank p95, sort durations and take item ceil(0.95 × n), counting from one. Describe small samples as lab measurements. Separate simulated latency from real model time.

### Decision · January 10–12

| Jan | Build | Evidence to keep |
| --- | --- | --- |
| 10 | Replay M1–M8 independently with reset state. | Record pass count out of eight and diagnose failures. Keep the regression test. |
| 11 | Run the diff-only baseline and your chosen reviewer once each on the eight held-out cases. Keep the settings fixed. | Side-by-side counts, false alarms, missed bugs, invalid reviews, one trace and memory pass count. Do not tune on this result. |
| 12 | Give a five-minute demo of one successful review and one failure. Explain a design trade-off without notes. | Actual nights studied, labs completed, interview scores, remaining failures and a January decision. |

**Suggested January rule** — Continue building NeroAI if all eight memory cases pass, repo boundaries hold, the reviewer catches at least as many held-out bugs without more false alarms or invalid reviews, and you can explain a failure from its trace. If the scores tie, prefer the simpler solution unless the extra complexity has a measured benefit. If a condition fails, spend the next available week on that specific gap. If evidence is missing, run the missing comparison first. Eight cases are a learning checkpoint, not a production release test.

## January–April 2027 · Next steps

Start after the decision and any required repair. Each row is a sequence for the whole period. Take one step per session, usually three AI sessions per week. Leave one buffer and one rest day each week. Drop optional work first. Carry remaining depth into May if needed.

| Window | Build on existing practice | Focused checks in order |
| --- | --- | --- |
| Jan 13–24 | Move from calling embeddings to the math and ML behind them. | Calculate dot product, norms and cosine by hand → compare normalized rankings in Python → fit a tiny classifier and explain loss, train/dev split and overfitting. |
| Jan 25–31 | Connect prompt text to model inputs. | Compare tokenization of identifiers and prose → count a prompt against a context window → predict which evidence truncation removes. |
| Feb 1–14 | Use vectors and tokens to understand transformers. | Compute one masked attention row from queries, keys and values → trace residuals and feed-forward layers through a decoder → follow logits through softmax and compare temperature and top-p on a fixed distribution → explain inference and KV cache costs. |
| Feb 15–28 | Extend vector search and query translation practice using the December retrieval baseline. | Compare chunk boundaries → try one query transformation → select evidence under a token budget → test compression for lost facts. Change one variable per run and track relevant source IDs, Hit@3, MRR@3 and token cost on development queries. |
| Mar 1–14 | Extend LangGraph, tools, memory and handoff practice. | Draw a fixed workflow versus a planning loop → validate tool arguments → resume interrupted execution from state → test human approval and guardrails on an untrusted instruction. Optional orchestration experiment compares manager and handoff ownership on one failure. |
| Mar 15–31 | Extend queued retrieval into a small review service. | Map API, database and worker boundaries → follow an async job across distributed workers with trace IDs → replay duplicate delivery after timeout → test tenant-scoped caching and isolation → measure concurrency limits and streaming cancellation. Check for duplicate writes and prompt injection across trust boundaries. |
| Apr 1–14 | Use the scorer and traces to operate a service. | Compare model quality, tokens, cost and p95 → simulate fallback on failure → deploy a sandbox version → monitor errors and coverage and rehearse rollback. Use fresh dev cases and keep the January holdout sealed against tuning. |
| Apr 15–30 | Extend [local Gemma practice](../12_fine_tuning/gemma.py) to serving and adaptation. | Compare inference engines and batching → estimate memory and test quantization if hardware permits → distinguish prompt, retrieval, full fine-tuning and LoRA for one recurring error. Optional tiny adapter run on separate training data with a fresh evaluation split. Record quality and resource trade-offs. |

**Parallel tracks** — After the lab, reserve separate weekly slots for DSA (arrays and hashing → stacks and queues → trees and graphs → complexity review) and backend depth (schema and indexes → transactions and isolation → worker concurrency and backpressure → scaling and recovery). On busy weeks rotate these slots. Never stack them onto a lab night.

## Interview record

Use three questions per topic, one at a time. Why choose this design over its alternative? What changes if one constraint tightens? How would you isolate a real or simulated failure using evidence? For each answer, give one point for a correct explanation supported by a concrete test or trade-off. Give a correction before moving on. Revisit any topic below 2/3 with a fresh scenario. Keep interview scores separate from implementation progress.

| Topic | Scenario | Score / 3 | Follow-up |
| --- | --- | --- | --- |
| Memory | A preference survives a delete or appears for another user. | — | — |
| Search | A symbol matches in two repos and a paraphrase has no literal match. | — | — |
| Evals | Fewer false alarms come with more missed bugs. | — | — |
| Tracing | Tail latency doubles while median latency stays flat. | — | — |

## Progress log

Blank fields mean unconfirmed. Append rows beyond Jan 12 as needed. Update the dated row from an explicit check-in or observed test result. Preserve earlier results when adding a retry. Use the date actually studied for minutes and identify any carried-over lab in the evidence column. A study night needs positive minutes. A finished lab needs the concept explained, the experiment run, the Notion takeaway confirmed and an observed result. A failed test with a diagnosis counts as a completed experiment. Passing the topic's tests is a separate outcome.

| Date | Minutes | Explained | Ran test | Notion | Result or blocker |
| --- | ---: | --- | --- | --- | --- |
| Dec 14 | — | Yes | Yes: fresh-process reads from `18_memoery/memory.db` | Pending | Restart check confirms T1 returns the one-off instruction and saved preference; T2 returns only the saved preference. User explained the thread-scoped versus cross-thread preference behavior. Study minutes were not reported. |
| Dec 15 | — | — | Yes: isolated M3/M4 read checks | Pending | Task complete: `true` (practical). `18_memoery/02_user_repo_scop.py` stores user, repo, key, source and version. Verified Asha/shop returned `bullet_points`, Dev/shop returned `None`, and Asha/billing returned `None` in a clean database. Explanation and study minutes remain unconfirmed. |
| Dec 16 | — | — | Yes (user-reported) | Done | Task complete. M5–M6 covered conflicting preferences, duplicate events and deletion from storage and cache. |
| Dec 17 | — | — | Yes (user-reported) | Done | Task complete. M7–M8 covered expiry and rejecting writes from PR comments. M1–M8 pass count unreported. |
| Dec 18 | — | — | — | — | — |
| Dec 19 | — | — | — | — | — |
| Dec 20 | — | — | — | — | — |
| Dec 21 | — | Yes (dense concepts in Notion) | Yes (saved run) | Done | Dense baseline verified. Hit@3 11/12, MRR@3 0.875, no wrong-repo IDs. Q09 diagnosis added by assistant Dec 22. Study date and minutes unconfirmed. |
| Dec 22 | — | — | — | Done (user-reported) | BM25 Notion takeaway confirmed by user. Practical test result and study date/minutes unconfirmed. |
| Dec 23 | — | — | — | — | — |
| Dec 24 | — | — | — | — | — |
| Dec 25 | — | — | — | — | — |
| Dec 26 | — | — | — | — | — |
| Dec 27 | — | — | — | — | — |
| Dec 28 | — | — | — | — | — |
| Dec 29 | — | — | — | — | — |
| Dec 30 | — | — | — | — | — |
| Dec 31 | — | — | — | — | — |
| Jan 1 | — | — | — | — | — |
| Jan 2 | — | — | — | — | — |
| Jan 3 | — | — | — | — | — |
| Jan 4 | — | — | — | — | — |
| Jan 5 | — | — | — | — | — |
| Jan 6 | — | — | — | — | — |
| Jan 7 | — | — | — | — | — |
| Jan 8 | — | — | — | — | — |
| Jan 9 | — | — | — | — | — |
| Jan 10 | — | — | — | — | — |
| Jan 11 | — | — | — | — | — |
| Jan 12 | — | — | — | — | — |
