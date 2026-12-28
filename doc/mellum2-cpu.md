# Mellum2 CPU training on this Windows laptop

Run from the project root in PowerShell.

```powershell
.\Start-Mellum2-CPU.ps1
```

For a short first session, use ` .\Start-Mellum2-CPU.ps1 -Limit 1 ` to process one additional example. The ordinary command then continues the same run. The default is four CPU threads. Use `-Threads 2` to reduce CPU use if necessary. Plug the laptop into power. Sleep suspends progress.

## Stop and continue

In a second PowerShell window in the project root, request a stop after the current example.

```powershell
New-Item -ItemType File -Force runs\mellum2-cpu-v1\pause
Get-Content runs\mellum2-cpu-v1\status.json
```

Wait for the training window to return to the prompt. Ctrl+C or an unexpected shutdown can lose the example currently in progress. Run the same launcher again. If a pause file was left behind, the next launch stops after one example and clears the request.

The authoritative state is `runs/mellum2-cpu-v1/checkpoint.pt`. Each completed example replaces it atomically. Keep the entire run folder, the local Ollama model, tokenizer files and dataset. The file contains trainable weights, AdamW moments, partial gradients, position in a fixed shuffle, loss history and PyTorch RNG state. A file lock prevents concurrent writers. The status file is a summary and can briefly lag the checkpoint. No checkpoint exists until the first successful backward pass.

## Experiment

This experimental CPU implementation uses the local JetBrains Mellum2 Instruct Q6_K Ollama blob and the installed Windows Ollama ggml-base.dll. It checks the exact blob SHA-256 and vocabulary. It uses tokenizer.json and chat_template.jinja in runs/mellum2-base from JetBrains/Mellum2-12B-A2.5B-Instruct revision 273d9c1c6882ac8e1562e5b7e043857d35a787b6. The incomplete safetensors download is unused. The launcher requires no model download. This is a separate experiment from the GPU script and its optimizer checkpoints are incompatible.

The base stays frozen. PyTorch expands individual matrices to float32 during forward and backward. All 28 layers train rank-8 query and value adapters with alpha 16, AdamW at 0.00005, four examples per update, one epoch, 1,214 updates. The loss covers assistant tokens. The 30-book manifest is checked on startup. The 1,025 validation and 609 final test records are excluded from optimization. Evaluate separately before deployment. A completed run exports adapter_model.safetensors and adapter_config.json. No Ollama model or Book Chat configuration is modified.

The standalone CPU implementation still needs a real backward pass, a comparison with reference model outputs and an adapter reload check. A small synthetic test verifies resume behavior independently.
