# Mellum2 on a Runpod GPU

The CPU baseline is complete. The Windows launcher never rents, starts, stops or terminates a Pod. Its Start action runs training inside an already running Pod.

## Before paying for compute

Use a private Linux PyTorch Pod with an A40 or comparable BF16 GPU, direct SSH over TCP and the laptop public key registered. Plan for 100 GB of persistent storage mounted at /workspace. The earlier 50 GB overlay filesystem is ephemeral. Choose a volume disk for stop/start on one Pod or a network volume for reuse across compatible Pods. Check the console for storage pricing, location and persistence before provisioning. Keep a local backup of results. Storage may still incur charges when compute is off.

Use PowerShell at the repository root. The following command is local only.

~~~powershell
.\Runpod.ps1 Prepare
~~~

This builds runs/tokipona-runpod.zip with three dataset splits, their manifest, the trainer, an empty package initializer and the Pod runner. It contains private book material. Keep it outside Git. No SSH key, server settings, PDFs, CPU checkpoint or model weights are included.

## Connect when ready

Read the new public address and mapped port from Connect → SSH over exposed TCP. A stop/start can change them. The placeholder below is for an offline preview only.

~~~powershell
.\Runpod.ps1 Configure -Address 192.0.2.1 -Port 2222 -Preview
.\Runpod.ps1 Configure -Address (Read-Host 'Pod IPv4') -Port (Read-Host 'Mapped SSH port')
.\Runpod.ps1 Check
~~~

Configure creates a managed tokipona-runpod.conf in your Windows .ssh directory and adds an Include to its config, backing up any existing config on first edit. Only the dedicated alias is managed. Verify the endpoint and host fingerprint on first use. If SSH fails check Connect again and confirm the account public key is installed in the new container. Never upload the private key. Enter the passphrase locally when prompted.

Check shows the GPU and disk mount. Check and Upload refuse a missing /workspace mount or an overlay mount. Confirm separately that the mount is persistent in the console. Upload is for the first deployment on an empty workspace. It refuses to overwrite an existing trainer. For an existing upload, run .\Runpod.ps1 Sync before Setup to refresh only the two Python scripts. Sync backs up their previous versions under runs/update-* and refuses an existing full GPU run. Use one Pod per workspace.

~~~powershell
.\Runpod.ps1 Upload
.\Runpod.ps1 Setup
.\Runpod.ps1 Code
~~~

Upload sends the private ZIP over SCP, checks SHA-256 and validates all splits again. Setup creates a virtual environment inheriting the template PyTorch, checks CUDA and BF16 and records packages in runs/environment.txt. Code opens /workspace/tokipona in VS Code Remote SSH. Select Linux and /tmp/tokipona-runtime/.venv/bin/python if prompted. Changes in this window affect remote files. There is no automatic sync with Windows. After a container change verify the same PyTorch and Python versions and rerun Setup if required.

## GPU and cache

The 24 GB RTX PRO 4000 selects experimental NF4 QLoRA. Setup checks the bitsandbytes CUDA kernel. A 48 GB A40 selects BF16. Smoke tests the actual model, including memory used by any experts left unquantized. If it fails, inspect the error before attempting Start. Use a 48 GB Pod for BF16 if NF4 does not fit.

The virtual environment, cache and lock live on the local Linux container filesystem to avoid relying on object storage for symlinks and process locks. After a container reset rerun Setup and expect a fresh model download. Keep datasets, metrics and checkpoints on the mounted volume. Verify its actual quota and persistence in the console.

## Run and recover

~~~powershell
.\Runpod.ps1 Smoke
.\Runpod.ps1 Start
.\Runpod.ps1 Status
~~~

Smoke downloads the pinned Hugging Face checkpoint to /tmp/tokipona-runtime/hf and uses the eight longest training examples. It saves after one update, reloads in another process, completes the second update and evaluates four validation records. Keep the session connected during setup and smoke. Full training starts fresh in the background and survives an SSH disconnect. Check Status for startup errors. Wait for initial validation before the first resumable checkpoint. The GPU run uses 4,853 examples, 1,214 updates, 1,025 validation records before and after training, and no final test examples.

~~~powershell
.\Runpod.ps1 Pause
.\Runpod.ps1 Status
~~~

Wait for Worker idle and a pause confirmation before stopping compute. The launcher saves a rolling checkpoint after every full update, including adapter, optimizer, RNG states, metrics and deterministic data order. Interrupted updates are replayed. Resume checks model revision, software, dataset hashes and training settings. Resume works only for this GPU run. It cannot load the CPU Q6_K checkpoint. After a Pod stop, reconnect using Configure and Check before resuming on the same volume.

~~~powershell
.\Runpod.ps1 Resume
.\Runpod.ps1 Status
~~~

If interrupted before initial validation produced checkpoint.pt, preserve the failed directory under another name before a new Start. If the final export or validation was interrupted, Resume repeats it from the last update. When status reports Validated and exported, download the completed run.

~~~powershell
.\Runpod.ps1 Download
~~~

Check runs/gpu-export-*/mellum2-gpu-v1 for adapter, tokenizer, metrics.jsonl, run.json and checkpoint.pt before releasing resources. Retain the original volume until the copy is verified. Stop idle compute from the console. Compare the mean loss and seconds per update for matching windows. GPU timing excludes checkpoint writes, setup and validation. Record total billed runtime separately. The GPU base uses BF16 or NF4 and the local frozen base is Q6_K, so measured quality differences may reflect precision. Evaluate both against the reserved 609 test examples separately.
