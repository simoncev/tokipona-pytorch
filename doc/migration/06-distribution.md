# Phase 6 - Windows reader distribution and installer

The [builder](../../distribution/build.py) assembles a private Windows x64 release from the merged SmolLM2 export, a [published collection](03-collection.md), the reader applications and their runtime dependencies. The [installer](../../distribution/install.py) runs from the extracted release. The reader needs neither the repository nor a system Python installation.

## Install

1. Use a trusted copy of Tokipona-0.1-win-x64.zip. Compare its SHA-256 with the value printed on the build machine using Get-FileHash. The internal manifest checks integrity, but the archive is unsigned.
2. Allow around 8 GB free for the download, extraction and installed files. Extract the entire ZIP to a short local folder. Run Install.cmd from the extracted directory. No administrator privileges or package downloads are required.
3. Open Book Chat.cmd in %LOCALAPPDATA%\Tokipona. A terminal stays open and the browser connects to [Book Chat](http://127.0.0.1:3000/chat). Press Ctrl+C to stop the server. Open Book CLI.cmd for the terminal reader.
4. Keep the installed directory writable. The reader saves caches under app/indexes and question logs under app/runs. You can remove the extracted setup folder after successful installation.

To choose another destination, run the following from the extracted folder in PowerShell. The destination must be new. Short paths help on Windows systems with path length limits.

```powershell
.\Install.cmd --target "$env:LOCALAPPDATA\Tokipona-test"
& "$env:LOCALAPPDATA\Tokipona-test\Book CLI.cmd" --book decoding-llms --question "What is LoRA?"
```

The installer checks SHA-256 hashes, unpacks into a fresh sibling directory, loads the books and CPU model and only then renames the staged reader. It refuses to replace an existing folder. For updates, install side by side. To uninstall, stop the reader, preserve any logs you want and remove the installed directory. There are no system services or registry entries.

## Choose a backend

The packaged launchers use app/config/torch-bm25.toml. This runs on CPU without Ollama. The optional [Ollama profile](05-backends.md) requires an existing local Ollama installation with the specified answer and embedding models. To use it from the installation directory run

```powershell
& ".\Book Chat.cmd" --config ".\app\config\ollama-minilm.toml"
```

Stop any other server using port 3000 first, or add --port 3001. Source validation can result in excerpts only. Check answers against the original pages.

## Build a release

On the development machine use 64-bit Windows CPython 3.11 or later with the project CPU environment. The builder copies the base interpreter, standard library, native dependencies and installed wheel files for CPU PyTorch, Transformers, SentencePiece and their declared dependencies. The private Python search path excludes the development environment. The release manifest records versions, collection identity and setup checksums.

```powershell
.\.venv\Scripts\python.exe -m distribution.build
```

Default inputs are collections/books-v1 and models/tokipona-decoding-llms-v1. The builder accepts --collection and --model-dir for another published collection and a compatible merged export with the same tokenizer layout. Use --output for another ZIP filename. The builder refuses to overwrite an existing release. The default output is dist/Tokipona-0.1-win-x64.zip.

Only the declared book sources, passages, manifest and named model files ship. Training datasets, model training directories, research applications, evaluation protocols, developer launchers and existing logs and indexes stay out of the package. Browser assets are already compiled. No Node.js or TypeScript installation is needed.

The release contains complete book files and model weights. Keep it private and confirm redistribution rights for the contents before external sharing. Generated releases are excluded from Git.

## Local verification

The Phase 6 Windows x64 package used Python 3.14.2, PyTorch 2.15.0+cpu and Transformers 4.57.6. The initial release ZIP was 2,025,569,462 bytes with SHA-256 `b9055a407a85393bd995075630c85d262abe7448f0fdfec12dcf5bb25118f05d`. A rebuild can have a different hash. Use the builder's output for each new release.

The installed interpreter used only private paths. The CLI answered a LoRA question with a chapter 5 reference. The web server reported 30 books and 13,102 passages, served the compiled assets, selected a quotation and returned a PDF identical to the published source. These checks used a separate directory on the development machine.

## Phase 7 handoff

Test the ZIP on a separate Windows x64 PC without development tools or Ollama. Check native DLL prerequisites, CPU compatibility, startup with networking disabled, browser launch, a cited PDF, an EPUB question, a second startup with a warm cache and removal. The local isolation check cannot establish clean-PC compatibility.
