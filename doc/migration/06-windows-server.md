# Windows x64 server with llama.cpp

Use Tokipona-0.1-win-x64-presentation.zip on a trusted Windows x64 host. This edition ships a private Python runtime, the compiled Book Chat frontend, all 30 books, the Q8_0 GGUF export and llama.cpp b13304 CPU binaries. It uses BM25. No GPU, Ollama, PyTorch installation or model download is needed. The desktop ZIP remains separate.

## Install and run

Transfer the private ZIP to the server and compare its SHA-256 with the trusted build output. The tested archive has SHA-256 `5ed516b6c5d687c8db57ae5bb4e8043631d90dcfaf9d77afc4035652a19ea0d7`. A rebuild may differ. The archive is unsigned. Keep the books, model and question logs private.

Extract the entire ZIP and run Install.cmd. The default installation is %LOCALAPPDATA%\TokiponaServer. For an explicit location use these PowerShell commands from the extracted directory.

```powershell
.\Install.cmd --target C:\Apps\TokiponaServer
& 'C:\Apps\TokiponaServer\Book Server.cmd' --check
& 'C:\Apps\TokiponaServer\Present.cmd' --threads 4 --port 3000
```

Use a new, writable directory. The installer validates the package, loads the GGUF and requests a structured response before publishing the directory. On a missing DLL error, check the Windows x64 runtime prerequisites and retain the console error. No firewall or account settings are changed.

The launcher runs in the foreground. Keep the session alive. Stop with Ctrl+C before updating or removing the installation. There is no auto-start service. The server stores questions and responses under app/runs. To keep an older installation, choose a fresh target such as C:\Apps\TokiponaPresentation. Stop the earlier server if it occupies port 3000.

## Direct audience access

Launch Present.cmd and share the displayed address that attendees can reach, for example http://192.168.1.100:3000/chat. They only need a browser. Test the URL from a phone on the audience network before the presentation. Allow inbound TCP 3000 for the intended audience on the Windows host and any upstream firewall. Guest Wi-Fi client isolation may block direct access.

- Present.cmd listens on all IPv4 interfaces. To limit access to one interface, use `Present.cmd --bind 192.168.1.100` with the actual address assigned to the host.
- If attendees connect through a DNS alias or a public IP, run `Present.cmd --public-host books.example.org` or supply the public IP. Supply only the name or address. Configure DNS and routing separately and use the same port at both ends. The browser Host and Origin must match.
- For a local-only demonstration use Book Server.cmd. The llama.cpp endpoint always stays on loopback with a per-launch key.
- Presentation mode serves plain HTTP without authentication. Anyone who can reach the port can read the passages, download full PDFs and submit questions. Only share books you are permitted to distribute. For external events, restrict access to the event network. Close the server after the session.
- One model request runs at a time. Up to five others can wait for 90 seconds. Additional requests receive HTTP 429. For a large audience, project the presenter browser and take questions in turns.

## Rebuild

Use the [pinned Windows CPU release](https://github.com/ggml-org/llama.cpp/releases/download/b13304/llama-b13304-bin-win-cpu-x64.zip) and the exported GGUF plus gguf_export.json in models/tokipona-decoding-llms-v1. From the repository root run

```powershell
.\.venv\Scripts\python.exe -m distribution.build --llama-zip dist/llama-b13304-bin-win-cpu-x64.zip --output dist/Tokipona-0.1-win-x64-presentation.zip
```

The builder checks the upstream archive digest and the model export checksum. Use --output to choose another ZIP filename. Omitting --llama-zip builds the original desktop edition.

## Verification

A local installation using the packaged interpreter loaded 13,102 passages, served the chat page and handled contextual and quotation requests without installed Python packages. The contextual answer to “What is assembly language?” avoided repetition but described an assembler. The quotation request for LoRA returned excerpts only. Check answers against the source pages. Actual remote connectivity, native runtime prerequisites and a clean Windows Server installation remain to be tested.
