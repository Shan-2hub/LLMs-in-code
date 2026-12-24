# Topic 6 — LLMs in Code: Final Technical Report

**Assessment:** LLMs in Code | **Date:** 24 December 2026

## Executive summary
This submission implements five experiments covering token accounting, context pressure and sliding-window retrieval, sampling behaviour, native function calling, and caching/model routing. Recorded results: 0.0% mean token-estimation error across 20 prompts; 12/12 context-grid retrieval checks and 3/3 sliding-window checks passed; 120 sampling generations completed across six configurations; two native tools were called in parallel with matching tool-call IDs; and a repeated 100-request workload recorded 80 cache hits and 20 misses. Automated tests were reported as 2 passed.

## 1. Token accounting
Twenty short prompts were submitted. Predicted input-token counts were compared with provider-reported `usage.prompt_tokens`. All 20 matched exactly in the recorded run, giving a mean absolute percentage error of **0.0%**, within the assessment's 2% target. The estimator uses `tiktoken` with `o200k_base` and a calibrated chat-framing offset. This calibration is specific to the tested model and message format; provider usage remains authoritative.

## 2. Context pressure and sliding-window retrieval
The benchmark tested four document sizes (2,000, 8,000, 32,000 and 100,000 tokens) at three needle positions (5%, 50% and 95%). The recorded grid result was **12/12 successful**. A sliding-window retrieval pass at 5%, 50% and 95% returned the expected `ORCHID-4417` fact in **3/3 checks**. The tested cases demonstrate successful retrieval over these inputs. They do not establish a truncation threshold or prove lost-in-the-middle degradation; those phenomena require a benchmark that increases context beyond the effective limit or compares retrieval quality under controlled distractors.

## 3. Sampling and determinism
The same payment-retry prompt was sampled 20 times for each of six combinations: temperatures 0, 0.7 and 1.2 crossed with top-p 1.0 and 0.3. Unique-output rates were 45%, 80%, 100%, 85%, 100% and 75%, respectively. All configurations achieved 100% under the implemented keyword rubric (response contains an idempotency term and a condition marker such as only/if/when). This rubric is not a semantic or human correctness review. Higher temperature produced fully unique outputs at top-p 1.0 in this run. For agent decisions, temperature 0 is the conservative choice to favour repeatability; correctness must still be validated independently.

## 4. Native tool calling
The model requested `get_weather` and `fx` in one assistant turn. The implementation executed both concurrently and appended each tool response with its corresponding `tool_call_id`. The trace shows correct association. Both functions are deterministic **mocks**: weather is not live, and the USD/INR value of 83.2 is a fixed illustrative rate, not a current exchange quote.

## 5. Cost control, caching and routing
The 100-request repeated workload recorded **80 cache hits**, **20 misses**, an **80% hit rate**, and **$0.00658775** in measured API spend for cache misses using the project's configured starter price constants. On the 10-case answer-key check, baseline and routed accuracy were both 100%. The spend figure is pricing-configuration dependent and should be recomputed against current provider pricing before external financial claims. The accuracy check is small and uses simple answer-key substring matching.

## Tests and reproducibility
The user-reported test run was `python -m pytest -q` with **2 passed**. Dependencies are pinned in `requirements.txt`. API credentials are loaded from `.env`, which is excluded by `.gitignore`; `.env.example` contains placeholders only. Run individual experiments using the commands in the README. Re-running experiments makes live API calls and may incur charges.

## Reflection and limitations
The experiments illustrate that practical LLM systems need measurement around usage, context selection, sampling, tool orchestration, and spend. Token estimates are useful for preflight budgeting but should be checked against provider usage. Sliding windows can recover facts from selected regions, but successful retrieval on a small grid is not evidence that model context limits or position sensitivity have been fully characterized. Sampling diversity and rubric accuracy measure different properties: a varied answer can still be wrong, and a keyword rubric can overstate correctness. Native tool calls require exact ID preservation and careful argument validation; this project uses mocks to keep the demo deterministic. Exact-match caching is effective for repeated identical prompts, while a heuristic router needs broader quality evaluation to ensure harder requests are not under-routed.

Future work includes a deliberately over-limit context test, adversarial distractors, human-reviewed semantic scoring, a larger routing benchmark, cache invalidation and privacy tests, and refreshed model pricing. Overall, the five requested experiment areas have working implementations and recorded evidence, with the context/truncation and evaluation limitations stated above.
