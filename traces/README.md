# JSON traces

- native_tools.json: actual user-provided trace showing two parallel mock tool calls and matching IDs.
- token_accounting_trace.json: summary of the recorded 20-prompt token experiment.
- context_retrieval_trace.json: summary of the recorded context grid and sliding-window retrieval checks.

The token and context summary traces are derived from the user's reported run outputs; they are compact evidence summaries, not raw provider request logs.
