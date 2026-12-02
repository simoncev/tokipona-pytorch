# Controlled Ollama console

Run from the project directory in PowerShell:

```powershell
.\.venv\Scripts\python.exe -m tokipona_torch.ollama_console
```

This client talks directly to the local Ollama HTTP API. It attaches no book passages,
search results, or metadata to the prompt. It neither trains nor changes a model.
Ollama must already be running; the desktop app can remain open as its server.

Each request starts fresh by default. Startup displays the selected model, the
effective system instruction, generation settings, and the session log path.
The stored model system instruction is copied explicitly into requests; use
`--system-file path/to/system.txt` to supply a different nonempty UTF-8 instruction.
`/system` displays the selected instruction again. The model's chat template still
runs inside Ollama and is captured in the log rather than rendered by this client.

## Try the quotation test

Enter `/paste`, paste the following text, then enter `/send` on a separate line:

```text
Contributor: Hadi Hariri.
Passage: “Don’t believe that you have nothing to share. We all do.”

Return the contributor’s name, followed by the passage copied exactly.
```

Blank lines are preserved in `/paste` mode. `/cancel` discards the buffer. Only
`/send` and `/cancel` are commands inside that mode; other lines are literal text.
One-line prompts can be entered directly at `You>`.

After an answer, enter `/compare`. It sends the same last prompt independently to
the selected model and `tokipona-base-v1`, with the same explicit generation options
and no prior conversation. Neither comparison answer enters history. Differences
in stored system instructions, templates, or model parameters produce notices.
With our two existing model tags these configurations should match.

To compare a saved prompt without interactive input:

```powershell
.\.venv\Scripts\python.exe -m tokipona_torch.ollama_console --prompt-file question.txt --compare
```

Prompt files retain CRLF/LF characters; an optional UTF-8 BOM is removed. Interactive
multiline input joins entered lines with LF. This distinction is recorded in the
exact request JSON and can matter when reproducing a test.

## Controls

| Command | Effect |
|---|---|
| `/model tokipona-base-v1` | Switch model; clear conversation |
| `/model tokipona-book-v1` | Switch back; clear conversation |
| `/history on` | Include earlier successful exchanges from this point |
| `/history off` | Clear conversation and return to fresh requests |
| `/reset` | Clear conversation without changing history mode |
| `/settings` | Show options, model, comparison model, and log path |
| `/system` | Show effective system instruction |
| `/request` | Show the last exact request JSON |
| `/set num_predict 512` | Increase output limit; clear conversation |
| `/set temperature 0` | Change a generation option; clear conversation |
| `/help` | Display all commands |
| `/exit` | Quit |

Use `--compare-model NAME` to choose the second model. `/compare` always uses fresh
messages, even when ordinary chat history is enabled. The last prompt remains
available after `/reset` or a model switch; it is not conversation history.

Defaults are CPU only, 4 threads, context 4096, output limit 256, temperature 0,
seed 42, and repetition penalty **1.0**. The latter is an explicit client choice;
earlier reports that left repetition penalty implicit are not identical protocols.
Other sampling defaults and stop markers still come from the server/model.
Use `--help` for startup options or `/set OPTION VALUE` for the displayed options;
GPU use remains disabled. Temperature zero and a seed aid repeatability but do not
guarantee identical results across runtime versions or model configurations.

Answers display elapsed time, input/output token counts, and stop reason. Reaching
the output limit produces a notice. The client waits for the complete response
rather than streaming, so a slow request may take time. Ctrl+C exits; cancellation
of the server's computation is not guaranteed.

## Inspect logs

Every session creates a new UTF-8 JSONL file under `runs/ollama-console/` (Git ignored).
Use `--log path/to/new-session.jsonl` to choose a path; existing files are rejected.
Each line is one JSON record:

- `session`: client settings and Ollama version.
- `model_snapshot`: model digest, full `/api/show` response (including template,
  system and stored parameters), effective system instruction and configuration hash.
- `request`: exact request body, unique request ID, and comparison ID when applicable.
- `response`: complete API response linked to the request, plus elapsed time.
- `error`: failed/interrupted chat request linked to its saved request.

Requests are flushed before inference. Failed exchanges never enter history.
Logs contain the complete prompts and answers. Model snapshots are captured once
per model per session; restart the client if you replace a model tag while it runs.
The log captures what was sent to Ollama, not the final tokenized prompt inside the
runtime. This client isolates the desktop UI while continuing to use Ollama's
inference engine; it cannot by itself establish whether a problem comes from the
weights, template, or engine.
