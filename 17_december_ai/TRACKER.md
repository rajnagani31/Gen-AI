# NeroAI review lab · 14–31 December 2026

**December question** — Can I build a reviewer that remembers the right preference, finds the right code, catches a real bug and explains a failure with evidence?

Use a small local exercise inspired by NeroAI. By December 31, aim to show a repeatable comparison against a simple reviewer and explain one engineering decision per topic. Keep DSA and a separate backend syllabus for the January decision. Use backend skills here for storage, isolation, retries and latency.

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

**Tonight, December 14** — Start at the current time. Use 20 minutes to predict M1 and M2, 20 to try them with two thread IDs and the rest to record what happened. A paper walkthrough counts as practice. Mark the test complete only after running it.

**Busy night** — Spend 20 minutes on one failing case and a Notion takeaway. Record partial progress. Resume the failed experiment first next time and drop optional work before adding hours.

## Experiments

Use [practice.json](practice.json). Its eight memory scenarios are independent. Reset state between them. Index only the documents for search. Use only the input field for a review. Keep expected answers outside prompts and indexes. A local stub can check storage, ranking logic or trace wiring. Label stub results clearly and leave model quality unmeasured until a real review is scored.

### Memory · December 14–17

Read [thread state and long-term memory](https://docs.langchain.com/oss/python/concepts/memory). Start with the fixed user in memory.py and the fixed session in handoff_agent.py. Change IDs in an isolated copy.

| Dec | Build | Evidence to keep |
| --- | --- | --- |
| 14 | Separate a one-PR instruction from a saved preference. Resume T1 and open T2. | M1–M2 expected and actual reads, before and after restart. |
| 15 | Scope durable reads and writes by user and repo. Store the preference key, source and version. | M3–M4 return zero out-of-scope records before constructing the prompt. |
| 16 | Handle conflicting preferences, duplicate events and delete propagation. | M5–M6 show one active value after retry and none after deletion, including cached reads. |
| 17 | Use a fake clock for expiry. Reject memory writes from a PR comment. Replay all eight cases. | M7–M8 plus total passed out of eight and a regression test. Explain any failure in the memory interview. |

### Search · December 18–21

Read [Qdrant hybrid queries and reciprocal rank fusion](https://qdrant.tech/documentation/search/hybrid-queries/). Work on code and rule retrieval for NeroAI. The corpus has 12 shop records and two deliberately confusing billing records.

| Dec | Build | Evidence to keep |
| --- | --- | --- |
| 18 | Index symbol and rule text with repo metadata. Filter by repo. Run dense search on Q01–Q12. | Save the top three IDs per query, target position, latency and any wrong-repo IDs. |
| 19 | Add BM25. Try the raw symbol and split snake_case tokens. Compare to dense retrieval on identical queries. | Report symbol and meaning hits separately, each out of six. Inspect the largest rank change or a tie. |
| 20 | Merge the two ranked lists using reciprocal rank fusion. Deduplicate by document ID and keep identical filters. | Work one query by hand, check it against code and compare first relevant ranks across all three methods. |
| 21 | Rerank five candidates with a simple exact-symbol boost or a reranker. Compare with fusion alone. | Report Hit@3, MRR@3 and latency. Keep the simplest method that works and defend it in the search interview. |

With one expected ID per query, **Hit@3** is the fraction of queries with that ID in the first three results. **MRR@3** averages 1 divided by its one-based rank, using zero for a miss. Keep the denominator at 12 and list the two six-query groups separately. Any billing result for a shop query is an isolation failure. This small tuning set can guide a choice, but cannot establish performance on unseen repositories.

### Evals · December 22–25

Read [offline datasets, evaluators and online feedback](https://docs.langchain.com/langsmith/evaluation-concepts). In the existing guardrail demo, the final assignment changes the input to `hi`. Give the test runner each actual review request and record routing failures separately.

| Dec | Build | Evidence to keep |
| --- | --- | --- |
| 22 | Expand D01–D03 to 12 development cases, six buggy and six clean. Set aside eight different cases, four of each, for Dec 30. | Versioned IDs, inputs, labels and reasons. Split by change pattern to avoid near duplicates. Freeze the holdout. |
| 23 | Run one reviewer with the diff only and then with retrieved evidence. Keep model, settings and output format fixed. | For each run record predicted bug, reason and evidence ID when needed. Count TP, FP, FN, TN and invalid or rejected reviews separately. |
| 24 | Hand-grade six responses for a correct explanation and supporting evidence. Compare with a blind model judge if available. | Keep agreement out of six, one disagreement or ambiguous case and a revised grading rule. A second manual pass is a fallback, never a model-judge result. |
| 25 | Change one prompt or retrieval setting. Repeat both versions on the same development examples. | Record fixes, new failures, repeat-run variation and the release rule before seeing the holdout. Defend false-alarm versus missed-bug costs. |

**Precision** = TP / (TP + FP). **Recall** = TP / (TP + FN). Report an undefined ratio as N/A. Record coverage as valid reviews divided by all requests. A rejected or invalid review stays visible as a failed end-to-end case. A correct bug label with the wrong explanation still fails the explanation check.

### Tracing · December 26–29

Read [traces and spans](https://opentelemetry.io/docs/concepts/signals/traces/) and [Python instrumentation](https://opentelemetry.io/docs/languages/python/instrumentation/). A local console exporter is enough.

| Dec | Build | Evidence to keep |
| --- | --- | --- |
| 26 | Give each review a root span and children for memory, search, generation and validation. | One trace tree and its case ID. Check parent IDs, durations and status. |
| 27 | Link evaluation case IDs to traces. Capture version, result IDs, token counts when available and timings. | Two comparable runs and a check that a synthetic private marker, raw diff and prompt never appear in the export. |
| 28 | Inject a slow lookup and a timeout. Limit retries, record each attempt and check for duplicate memory writes. | One failure trace, first slow span, retry count, final outcome and a single durable write at most. |
| 29 | Fix one cause. Replay the same workload at least 20 times per version. | Compare median and p95 latency, error count and quality on matched inputs. Explain the slow path in the tracing interview. |

Use the same machine, workload and warm-up policy. For nearest-rank p95, sort durations and take item ceil(0.95 × n), counting from one. Describe small samples as lab measurements. Separate simulated latency from real model time.

### Decision · December 30–31

| Dec | Build | Evidence to keep |
| --- | --- | --- |
| 30 | Run the diff-only baseline and your chosen reviewer once each on the eight held-out cases. Keep the settings fixed. Replay M1–M8. | Side-by-side counts, false alarms, missed bugs, invalid reviews, one trace and memory pass count. Do not tune on this result. |
| 31 | Give a five-minute demo of one successful review and one failure. Explain a design trade-off without notes. | Actual nights studied, labs completed, interview scores, remaining failures and a January decision. |

**Suggested January rule** — Continue building NeroAI if all eight memory cases pass, repo boundaries hold, the reviewer catches at least as many held-out bugs without more false alarms or invalid reviews, and you can explain a failure from its trace. If the scores tie, prefer the simpler solution unless the extra complexity has a measured benefit. If a condition fails, spend the first week on that specific gap. If evidence is missing, run the missing comparison first. Eight cases are a learning checkpoint, not a production release test.

## Interview record

Use three questions per topic, one at a time. Start with a design choice, change one constraint, then debug a real or simulated failure. For each answer, give one point for a correct explanation supported by a concrete test or trade-off. Give a correction before moving on. Revisit any topic below 2/3 with a fresh scenario. Keep interview scores separate from implementation progress.

| Topic | Scenario | Score / 3 | Follow-up |
| --- | --- | --- | --- |
| Memory | A preference survives a delete or appears for another user. | — | — |
| Search | A symbol matches in two repos and a paraphrase has no literal match. | — | — |
| Evals | Fewer false alarms come with more missed bugs. | — | — |
| Tracing | Tail latency doubles while median latency stays flat. | — | — |

## Progress log

This log starts empty. Update the dated row from an explicit check-in or observed test result. Preserve earlier results when adding a retry. Use the date actually studied for minutes and identify any carried-over lab in the evidence column. A study night needs positive minutes. A finished lab needs the concept explained, the experiment run, the Notion takeaway confirmed and an observed result. A failed test with a diagnosis counts as a completed experiment. Passing the topic's tests is a separate outcome.

| Dec | Minutes | Explained | Ran test | Notion | Result or blocker |
| --- | ---: | --- | --- | --- | --- |
| 14 | — | Yes | Yes: fresh-process reads from `18_memoery/memory.db` | Pending | Restart check confirms T1 returns the one-off instruction and saved preference; T2 returns only the saved preference. User explained the thread-scoped versus cross-thread preference behavior. Study minutes were not reported. |
| 15 | — | — | Yes: isolated M3/M4 read checks | Pending | Task complete: `true` (practical). `18_memoery/02_user_repo_scop.py` stores user, repo, key, source and version. Verified Asha/shop returned `bullet_points`, Dev/shop returned `None`, and Asha/billing returned `None` in a clean database. Explanation and study minutes remain unconfirmed. |
| 16 | — | — | — | — | — |
| 17 | — | — | — | — | — |
| 18 | — | — | — | — | — |
| 19 | — | — | — | — | — |
| 20 | — | — | — | — | — |
| 21 | — | — | — | — | — |
| 22 | — | — | — | — | — |
| 23 | — | — | — | — | — |
| 24 | — | — | — | — | — |
| 25 | — | — | — | — | — |
| 26 | — | — | — | — | — |
| 27 | — | — | — | — | — |
| 28 | — | — | — | — | — |
| 29 | — | — | — | — | — |
| 30 | — | — | — | — | — |
| 31 | — | — | — | — | — |
