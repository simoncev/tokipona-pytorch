# Windows HTTPS server

Use the Windows x64 HTTPS ZIP for Book Chat. This release includes Caddy 2.11.9, llama.cpp b13304, the Q8_0 model, private Python and the 30-book collection. Search uses BM25. The desktop and plain HTTP packages are separate.

## Email login

Use the private server.toml beside Start Server.cmd. For local development,
copy config/server.toml to distribution/server.toml if absent and run
Test SMTP Login.cmd from distribution. Remove the old brevo_api_key field.
Set the following fields in the private configuration.

[otp]
enabled = true
smtp_host = "smtp-relay.brevo.com"
smtp_port = 587
smtp_user = "YOUR_SMTP_LOGIN"
smtp_password = "YOUR_SMTP_KEY"
sender = "verified@example.org"

Use the provider's verified From address for sender. The password is stored
in plaintext. Restrict access to the server account. Keep the private file
out of Git, build templates and shared archives. Port 465 uses implicit
TLS. Other ports require STARTTLS before authentication. Restart after
changes. The first code request tests authentication and delivery.

Open /tokipona/ and request a code. Anyone who can reach the site and
verify an email address can access all books and download PDFs. Email
login replaces the guest prompt. Codes expire after 30 minutes, five
incorrect guesses, successful use or a new request for that address.
Wait one minute between sends. Limits per ten minutes are 10 sends per
IP and 100 total. One sign-in covers chat and all PDF links in the same
browser profile for eight hours. On a private device, select Remember
this browser for up to 30 days. Signing out ends access across tabs.
Restarting clears all codes and sessions, including remembered sessions.
Opening a PDF while signed out prompts for login and returns to that
page after verification. Email login requires HTTPS.

PDF page links share a private browser cache entry for each book. The
browser must check with the server before reusing a cached PDF. If access
is valid and the file is unchanged, the server returns 304 without sending
the PDF again. A changed file, a cleared or evicted cache, or a different
browser profile can require a new transfer. Signing out does not erase
cached files, close open PDFs or delete copies saved to Downloads.

## Private Tailscale startup

Install the HTTPS edition below. Skip the public DNS and router requirements for private use. Install Tailscale for Windows in Program Files, sign in and enable MagicDNS and [HTTPS certificates](https://tailscale.com/docs/how-to/set-up-https-certificates). Certificate transparency logs disclose the device hostname. Stop the public launcher first and leave TCP 443 free on the Tailscale interface.

```powershell
Set-Location "$env:LOCALAPPDATA\TokiponaHTTPS"
& '.\Start Tailscale.cmd' --check
& '.\Start Tailscale.cmd'
```

This shortcut forces private HTTPS for one launch. To use the normal launcher in private mode, set `enabled = true` and `provider = "tailscale"` under `[https]`. The launcher discovers the device's fully qualified `.ts.net` name and IPv4 address from Tailscale. It ignores the configured public domain and rejects an explicit `--domain`. If discovery fails, startup stops.

Caddy binds only to the Tailscale IPv4 address and gets certificates from the local Tailscale service on demand. No Serve or Funnel configuration is created. Allow authorized tailnet clients to reach TCP 443. Open the printed URL ending in `/tokipona/` from another connected device and sign in. The check command verifies discovery, Caddy configuration and inference. A browser visit verifies certificate issuance and connectivity.

## Before starting in public mode

- Verify that your chosen domain resolves to this server and that public TCP 443 reaches Caddy directly. Check both IPv4 and IPv6 if an AAAA record exists. Allow outbound HTTPS to Let's Encrypt and make sure any DNS CAA policy permits issuance.
- Ensure TCP 443 is free. IIS can continue using TCP 80. This configuration takes responsibility for the entire HTTPS hostname and returns 404 outside /tokipona/. It does not proxy the existing HTTP website. Do not use it unchanged if the hostname already needs other HTTPS routes.
- Stop any previous presentation launcher. Close public access to port 3000. The new reader binds to 127.0.0.1 and accepts requests only from its proxy with the expected host and a per-launch key. The model API uses a separate loopback port.
- Keep the ZIP private. It contains complete books and model weights. Give access only to an audience authorized to read and download the books.

## Install

Compare the ZIP's SHA-256 from Get-FileHash with the digest printed by the build script. Run `Install.cmd` after extraction. Choose one of the two modes to generate `server.toml` beside `Start Server.cmd`.

1. **Public Server** prompts for a DNS name such as `books.example.org` and saves `provider = "letsencrypt"`.
2. **Tailscale** saves `provider = "tailscale"` and `domain = "auto"`. Installation checks the private proxy template offline. The launcher discovers the actual device name on each start.

Extract the ZIP into a short path on Windows x64. Run Install.cmd from there using the account that will operate the server. The installer refuses to overwrite an existing folder. It verifies the payload, exercises a structured model response and parses the Caddyfile offline. No production certificate is requested during installation. For the default location, run these commands in PowerShell.

```powershell
Set-Location "$env:LOCALAPPDATA\TokiponaHTTPS"
& '.\Start Server.cmd' --check
& '.\Start Server.cmd'
```

The foreground launcher starts all three components. Open the printed audience URL in a separate browser. Check that the login prompt appears, then try a question and a cited PDF. In default guest mode, share the username **guest** and console password privately. Anyone with the shared password has the same privileges. Restarting changes the password. No credentials are embedded in the ZIP. Google sign-in and individual user accounts are not configured.

Press Ctrl+C to stop. This launcher does not install a Windows service. Keep it running in a persistent session for availability and renewal. Use the same account and preserve its Caddy application data, normally %APPDATA%\\Caddy. Keep the reader's app/runs question logs private.

## Server configuration

Edit `server.toml` beside `Start Server.cmd` and restart the launcher. The builder copies the [deployment template](../../config/server.toml) into the installation. Changing the installed file requires no rebuild. Run `& '.\Start Server.cmd' --check` to see the effective hostname and private port and verify the model and Caddy configuration without requesting a certificate.

- In [server], set domain to a DNS name without a scheme, port or path. The port setting controls the private loopback listener. The public HTTPS port remains 443. The threads setting controls CPU inference.
- In [https], enabled defaults to true in the template. Setting it to false starts only the local reader at http://127.0.0.1:3000/chat on the configured port without Caddy or authentication. The installer sets the provider according to your choice.
- Command-line settings override the file for one launch. For example, use `& '.\Start Server.cmd' --check --domain books.example.org --port 3012 --threads 2`.
- For an existing 0.1 HTTPS installation, stop the launcher and back up the files being replaced. Extract the server configuration update into the installed directory, preserving its app subdirectories. Run the check command and restart with the same Windows account. The update leaves the Caddyfile, certificate storage, model and books untouched.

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
