# Topic 6 — LLMs in Code

Five hands-on experiments: token accounting, context pressure, sampling, native tool calling, and cost control.

## Results snapshot
- Token accounting: 20 prompts; mean error **0.0%** in the recorded run.
- Context: 12/12 grid checks; sliding-window retrieval 3/3.
- Sampling: 6 configurations × 20 generations = 120; unique rates 45%, 80%, 100%, 85%, 100%, 75%; keyword-rubric accuracy 100%.
- Native tools: two parallel function calls with correct `tool_call_id` matching; deterministic mock tools.
- Cost control: 100 requests, 80 hits, 20 misses, 80% hit rate; $0.00658775 measured using configured sample prices; baseline/routed accuracy 100% on 10 keyword answer-key cases.
- Tests: 2 passed (user-reported). Details: [REPORT.md](REPORT.md).

## Setup (Windows PowerShell)
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```
Add your own `OPENAI_API_KEY` to `.env`. Keep it secret; `.env` is ignored by Git. Confirm configured model IDs are enabled for your account.

## Run
```powershell
python tokens.py
python context.py
python sampling.py
python native_tools.py
python router_cache.py
python -m pytest -q
```
These scripts make API calls and may incur charges.

## Layout
- `tokens.py`: token estimate vs provider usage.
- `context.py`: document-size/needle-position grid and sliding-window retrieval.
- `sampling.py`: six sampling configurations, 20 generations each.
- `native_tools.py`: parallel native function calls with ID-preserving results.
- `router_cache.py`: exact-match cache, heuristic model routing, spend evaluation.
- `outputs/`: JSON experiment summaries and evidence.
- `traces/`: JSON traces for tools, tokens, and context.
- `REPORT.md`: methodology, findings, limitations, reflection.

## Interpretation notes
Weather and FX functions are mocks, not live services. Sampling and routing accuracy checks are lightweight keyword rubrics. Context results show success in the tested matrix; they do not establish an observed truncation point or prove lost-in-the-middle degradation. Pricing constants are starter values and must be verified against current provider pricing before making financial claims.
