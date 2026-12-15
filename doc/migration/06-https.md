# Windows HTTPS server

Use **Tokipona-0.1-win-x64-https.zip** for [Book Chat](https://simoncev.org/tokipona/). This release includes Caddy 2.11.9, llama.cpp b13304, the Q8_0 model, private Python and the 30-book collection. Search uses BM25. The desktop and plain HTTP packages are separate.

## Before starting

- Verify that simoncev.org resolves to this server and that public TCP 443 reaches Caddy directly. Check both IPv4 and IPv6 if an AAAA record exists. Allow outbound HTTPS to Let's Encrypt and make sure any DNS CAA policy permits issuance.
- Ensure TCP 443 is free. IIS can continue using TCP 80. This configuration takes responsibility for the entire HTTPS hostname and returns 404 outside /tokipona/. It does not proxy the existing HTTP website. Do not use it unchanged if the hostname already needs other HTTPS routes.
- Stop any previous presentation launcher. Close public access to port 3000. The new reader binds to 127.0.0.1 and accepts requests only from its proxy with the expected host and a per-launch key. The model API uses a separate loopback port.
- Keep the ZIP private. It contains complete books and model weights. Give access only to an audience authorized to read and download the books.

## Install

The initial ZIP has 803,678,158 bytes. Verify it with Get-FileHash before extracting. Its SHA-256 is `6c5d4742978aeac43d9da2822f7a18f2091afa3f9b345efd3cd15c24df346a64`. Rebuilds can have a different digest.

Extract the ZIP into a short path on Windows x64. Run Install.cmd from there using the account that will operate the server. The installer refuses to overwrite an existing folder. It verifies the payload, exercises a structured model response and parses the Caddyfile offline. No production certificate is requested during installation. For the default location, run these commands in PowerShell.

```powershell
Set-Location "$env:LOCALAPPDATA\TokiponaHTTPS"
& '.\Start Server.cmd' --check
& '.\Start Server.cmd'
```

The foreground launcher starts all three components. Wait for Caddy to obtain its certificate and open [the audience URL](https://simoncev.org/tokipona/) in a separate browser. Check that the login prompt appears, then try a question and a cited PDF. Share the username **guest** and console password privately. Anyone with the shared password has the same privileges. Restarting changes the password. No credentials are embedded in the ZIP. Google sign-in and individual user accounts are not configured.

Press Ctrl+C to stop. This launcher does not install a Windows service. Keep it running in a persistent session for availability and renewal. Use the same account and preserve its Caddy application data, normally %APPDATA%\\Caddy. Keep the reader's app/runs question logs private.

## Routing and certificates

The [Caddyfile](../../distribution/Caddyfile) disables HTTP redirects and the HTTP-01 challenge. Caddy requests a separate Let's Encrypt certificate using TLS-ALPN-01 on TCP 443. No Java keystore or Windows certificate import is needed. Caddy strips the application prefix before forwarding authenticated requests. Chat assets, API calls and PDF links are relative to the application URL.

Use --port 3001 to change the private reader port or --domain another.example.org for another configured public hostname. These options do not create DNS records, configure firewall rules or modify IIS.

### Windows TCP keepalive warning

If the console reports "unable to set keepalive for new connection" with an unsupported socket option, add `keepalive_count -1` below `protocols h1 h2` in the global servers block of the installed caddy/Caddyfile. This keeps TCP probes enabled and lets Windows choose the probe count. Stop the launcher with Ctrl+C, run Start Server.cmd --check, then restart Start Server.cmd. The guest password changes. Open a fresh browser connection and check the console. No certificate changes or reinstall are needed.

## Build and test

Run the [PowerShell script](../../build-server.ps1) from the repository root. It creates dist if needed and downloads missing Caddy and llama.cpp ZIPs from their official GitHub releases. It verifies each download against the pinned SHA-256 digest. Subsequent builds reuse the local ZIPs. Keep the Python environment, merged GGUF export and published collection in place.

```powershell
.\build-server.ps1
```

Each run produces a timestamped ZIP in dist and prints its SHA-256. Supply -OutputPath to choose a different filename. Existing archives are preserved.

The packaged binaries were tested locally on loopback with a temporary certificate and test port. Tests covered the prefix redirect, authentication for the API, UI and PDFs, rejection of a foreign origin, a contextual answer and a cited PDF download. Public certificate issuance, remote firewall access and clean-PC verification remain deployment checks.
