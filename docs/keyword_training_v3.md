# Keyword SFT v3 training

This separate experiment uses the 400 keyword Q/A candidates from
`data/keyword_qa_v2/`, with training authorized by the user on 29 November 2026.
The candidate files remain unchanged. Approved experiment copies are frozen in
`data/keyword_sft_v3/` with hashes and the authorization basis.

The starting checkpoint is the original `models/SmolLM2-360M-Instruct`, with a
fresh LoRA adapter. It does not continue or replace either previous adapter.
All existing Ollama models remain unchanged.

Settings: CPU float32, four threads, batch size one, four epochs (1,600 updates),
learning rate 0.0002 with 5% warmup and linear decay, response-only loss,
rank-16 q/v LoRA in the final 16 layers. Four epochs are an experimental choice
for the smaller set of concise answers, not a guarantee of factual learning.
Recovery checkpoints save every 100 updates; the newest three are retained.
Validation runs every 200 updates and at the end.

Known-fact validation uses 21 differently worded questions about training facts.
Unseen-interview validation reuses the existing 33-example interview-disjoint
development set. These scopes are reported separately. Seven known-fact probes,
two unseen questions, and two general diagnostics have before/after generations.
Loss reductions do not establish factual accuracy. Final-test files remain sealed.

```powershell
# Initial run (use only if the run directory does not already exist):
.\.venv\Scripts\python.exe -u -m scripts.train_keyword_400

# Two-update save/reload check, in its own directory:
.\.venv\Scripts\python.exe -u -m scripts.train_keyword_400 --smoke --output runs/keyword-sft-v3-smoke-001

# Resume after interruption from the latest complete checkpoint:
.\.venv\Scripts\python.exe -u -m scripts.train_keyword_400 --resume
```

The default full-run directory is `runs/keyword-sft-v3-001/`. It records a
heartbeat, metrics, process and protocol metadata, recovery state, and baseline
generations. Successful completion produces an adapter, final validation,
before/after generations, a report, exact generation reload verification, and
`completed.json` with 1,600 steps and `smoke: false`.

The trainer holds a Windows file lease to prevent duplicate trainers for the same
run and requests temporary system/display wakefulness while its process lives.
This does not prevent manual sleep, forced restarts, or power loss. Telemetry is
disabled, and model loading uses local files in offline mode. No permanent power
plan changes are made. A `STOP` file in the run directory requests a graceful,
checkpointed stop; remove it before explicitly resuming.

The trainer runs in a live execution session. `progress.jsonl` retains structured
metrics and `heartbeat.json` records each update. The user-requested status check
is a single check after 30 minutes, not continuous monitoring. If that check cannot
access Windows, it must report the limitation without inferring training state.

This trainer does not export or register an Ollama model automatically.
