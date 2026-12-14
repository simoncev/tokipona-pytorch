# Phase 2 — Reading and research applications

Run these commands from the repository root in PowerShell. Start Ollama for the browser applications, the console and the CLI's optional Ollama backend. The two browser applications can run concurrently in separate terminals.

| Audience | Application | Command | Access |
|---|---|---|---|
| Reader | Book Chat | `.\applications\end_user\book_chat\start.ps1` | [Full collection](http://127.0.0.1:3000/chat) |
| Reader | Book CLI | `.\applications\end_user\book_cli\start.ps1 --book decoding-llms --question "What is LoRA?"` | Full collection, PyTorch by default |
| Research | Evidence | `.\applications\research\evidence\start.ps1` | [Evaluation](http://127.0.0.1:8766/) with trace and JSON export |
| Research | Interview CLI | `.\applications\research\interview_cli\start.ps1 --question "What does Hadi Hariri say about public speaking?"` | Living by the Code training interviews |
| Research | Ollama Console | `.\applications\research\ollama_console\start.ps1 --prompt "What is an algorithm?"` | Direct model inference, comparison and journaling |

Add `--backend ollama` to either book CLI to use Ollama. Only Interview CLI accepts `--source`. It retains the train-only split check and uses the archived adapter by default. For model comparison, pass `--compare` alongside the console prompt.

## What each application loads

The [reader applications](../../applications/end_user/) use the full index. The [research applications](../../applications/research/) own evaluation, interview data and direct model experiments. Neither group imports the other. [Shared application code](../../applications/shared/) handles local HTTP, terminal interaction and common display functions. It may import runtime and shared helpers. The [architecture tests](../../tests/test_architecture.py) prevent reader or common code from importing training, evaluation, research or compatibility modules, including through indirect imports.

Each web process serves its own HTML, CSS and JavaScript plus a shared answer display script. Book Chat returns answer and source data with quotation candidates for the unverified reading aid. Evidence returns the full record. Local trace files still go to `runs/full-book-logs` and `runs/evidence-client`. This separation organizes code and user interfaces. It does not provide access control between users on the same PC.

## Compatibility

The [0.1 commands](../0.1/source-map.md) remain available. The original `applications.server` hosts both pages on one selected index. Its default scope is full. Use `--scope evaluation` for the restricted index. Stop any existing server on the target port before switching between independent and combined launchers. Check `/api/config` for the application, scope, version and model. The root TypeScript build launcher still starts the combined server.

## Verification

Run `.\.venv\Scripts\python.exe -m unittest discover -s tests` to check the architecture, frontend assets, response fields and CLI options. The Phase 2 run passed 68 tests. Live checks covered both HTTP servers with 30 books, 13,102 full passages and 1,494 evaluation passages. The LoRA question returned cited answers in contextual mode and the existing excerpts-only fallback in quotation mode. Both CLI readers and the console generated answers. TypeScript and JavaScript checks passed. Browser rendering was not visually inspected.

The current readers use [prepared collections](03-collection.md) and the [independent runtime](04-runtime.md). The research tools retain their historical input requirements.
