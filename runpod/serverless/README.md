# Book Chat on Runpod

The worker only runs the GPU-trained Mellum2 model. Search, books, authentication and the CPU model stay on the Windows server.

## Build on the laptop

Run from the repository root with Docker Desktop running in Linux mode.

```powershell
.\runpod\serverless\Build.ps1
```

This checks the Ollama manifest and five blob hashes, builds a Linux AMD64 image from a restricted directory under `runs`, then tests it without network access. Allow space for an 11 GB copy plus Docker layers. The image contains private model weights. The script does not push it.

Use `.\runpod\serverless\Build.ps1 -TestOnly` to test the existing local image without rebuilding. Below 14 GiB of Docker engine memory the script checks the worker, SDK, Ollama executable and model checksums without loading weights. Otherwise it runs a CPU inference test. Neither check replaces GPU verification.

After creating a **private** Docker Hub repository, verify its visibility and substitute the exact name below. Do not push to a missing repository.

```powershell
$repo = 'USERNAME/tokipona-mellum2'
$image = "${repo}:gpu-dda12688-v1"
docker login
docker tag tokipona-mellum2:gpu-dda12688-v1 $image
docker push $image
```

## Endpoint

For a private Docker Hub image, the Runpod registry credential needs **Repo Read-only**. The similarly named **Repo Public Read-only** cannot pull private images and produces `IMAGE_AUTH_ERROR` before the worker starts. Docker's personal token covers all repositories the account can read. Use a dedicated account if you need narrower access. Keep the token in the registry credential form only.

Use a queue-based endpoint with the exact pushed image and read-only registry authentication. Select one standard 24 GB GPU per worker, zero active workers, one maximum worker, a 30-second idle timeout and 30 GB container disk. Keep the image entrypoint. No public Ollama port or additional model download is needed.

Test in the Runpod console before enabling the Windows integration.

```json
{"input":{"messages":[{"role":"user","content":"Reply with status OK in JSON."}],"format":{"type":"object","properties":{"status":{"type":"string","enum":["OK"]}},"required":["status"]}}}
```

Check for COMPLETED, a digest starting with `dda12688d40f`, positive `vram` in bytes, and an OK answer in `response.message.content`. Verify that the worker scales down after the test.

## Windows server

From the laptop project root, run `.\start-book-chat.ps1 -Runpod`. Enter the restricted Runpod API key at the hidden prompt. Open http://localhost:3000/chat and select **Mellum2 — Runpod GPU**. The other model entries still run locally.

For Windows HTTPS hosting, enter a restricted endpoint key during installation or edit the private `server.toml` beside `Start Server.cmd` and restart. The key is stored in plain text. Restrict file access to the server account. Leave the build template blank.

```toml
[runpod]
endpoint_id = "d9aiy49ejad3iy"
api_key = ""
```

`TOKIPONA_RUNPOD_KEY` and `TOKIPONA_RUNPOD_ENDPOINT` override the corresponding settings. Clear both variables and leave the key blank to disable remote inference.

The worker receives messages including the question and retrieved excerpts, and a JSON schema. Each draft, check or revision can create a separate paid job. The application leaves the CPU option available for manual fallback. No live GPU job runs during startup checks.
