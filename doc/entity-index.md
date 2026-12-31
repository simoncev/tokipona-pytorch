# Book entity index

Phase 2 builds a local SQLite database from the prepared collection. Phase 3 adds a person-name resolver. Phase 4 uses it in Book Chat alongside BM25 and optional MiniLM.

## Using entity search in Book Chat

Start or restart Book Chat after building the index. The welcome screen shows **+ NER** when the matching database loads. The reader uses the Python standard library to look up names. It does not run spaCy for each question. A missing or incompatible index leaves the existing retrieval path available.

Try **Who is Sejnowsky?** and choose the proposed spelling. Selecting a suggestion fills the question box for review. Press Send to search. **Who is J. Smith?** can offer several possible full names. The app only uses the selected book when a book filter is active. Clarification requests skip generation.

For a recognized person, the reader uses compatible spellings to find passages. Direct questions about a person require a matching mention. Other mentions can boost a passage without excluding the rest. BM25 and MiniLM still use the original question. Identity questions favor author records, while questions about a person's work downweight title and copyright pages. Quotation and Contextual modes share this retrieval path.

In Phase 5, the reader uses the wording of a question to recognize a request for identification. Only a person resolved by the entity index activates name filtering and the contextual answer check. For example, **Who is responsible?** and **Who is speaking?** use ordinary retrieval. **Who is Terrence J. Sejnowski?** can return an answer using an indexed alias such as Terry Sejnowski. The check looks for a compatible mention and cannot verify all facts about the person.

Recognition is conservative. Some technical terms look like names, and comparisons involving multiple people can fall back to ordinary search. With no usable entity index, the reader uses BM25 and any configured semantic search without guessing names or scanning the books for spelling suggestions.

## Inspect person aliases and suggestions

Pass a name, without the surrounding question. These commands use the existing index and require no rebuild.

```powershell
.\.venv\Scripts\python.exe -m scripts.build_entity_index --resolve "T. J. Sejnowski"
.\.venv\Scripts\python.exe -m scripts.build_entity_index --resolve "Sejnowsky"
.\.venv\Scripts\python.exe -m scripts.build_entity_index --resolve "J. Smith"
.\.venv\Scripts\python.exe -m scripts.build_entity_index --resolve "Sejnowski" --book deep-learning-revolution
```

The resolver builds an in-memory list from indexed PERSON spans, restricted to the selected book if supplied.

- **match** gives one candidate and the original spellings that point to that candidate alone. This is a search hint. A shared name can still represent different people.
- **ambiguous** lists possible names without assigning shared forms to a person.
- **suggestion** offers a spelling for user confirmation. Surnames of at least five letters can differ by one insertion, deletion, substitution or adjacent swap. Supplied given names and initials must remain compatible.
- **unknown** means no suitable match was found.

Initials, middle names, possessives and case variants are compared within surname groups. The small nickname list covers Terry (Terence or Terrence) and Geoff (Geoffrey) only when both forms occur in the same book and one expansion fits. spaCy can miss names and invent spans, and names with multiple surnames may require manual review. The resolver keeps the Phase 2 database unchanged.

## Inspect an existing index

Run these commands from the repository root in PowerShell. Both use the standard Python library and the project source. No model download or Ollama process is required.

```powershell
.\.venv\Scripts\python.exe -m scripts.build_entity_index --verify
.\.venv\Scripts\python.exe -m scripts.build_entity_index --lookup "Terrence J. Sejnowski"
.\.venv\Scripts\python.exe -m scripts.build_entity_index --lookup "Sejnowski"
```

Lookup normalizes Unicode, letter case and whitespace. Each category has its own count and up to ten sample references. Full names and surnames are separate entries. A failed lookup can mean the model missed the mention or included it in a longer span.

## Build from the books

The separate CPU environment keeps the training and server dependencies unchanged. Only the first two commands require setup, and only the package installation needs internet access.

```powershell
.\.venv\Scripts\python.exe -m venv runs\ner-env
.\runs\ner-env\Scripts\python.exe -m pip install -r requirements-ner.txt
.\runs\ner-env\Scripts\python.exe -m scripts.evaluate_ner
.\runs\ner-env\Scripts\python.exe -m scripts.build_entity_index
```

The optional evaluation writes `runs/ner-phase1.json`. The builder defaults to `collections/books-v1`. Use `--collection DIRECTORY` for a different prepared collection. The manifest checksum selects the index directory under `indexes/entities/<manifest SHA256>/entities.sqlite3`. The generated database is excluded from Git.

## Data and verification

- `metadata` records the manifest checksum, schema version, spaCy and model versions, and mention count.
- `books` and `passages` preserve all references, including passages with zero entities.
- `entities` groups mentions by normalized name and label. Identical names can refer to different people.
- `mentions` preserves each original span. Offsets are Python character positions in the prepared passage, starting at zero and excluding the end position.
- `entity_counts` reports mentions, distinct passages and distinct books per name and label. Overlapping passages can contain the same words.
- `citations` joins mentions with titles, passage IDs and PDF pages or EPUB chapters and hrefs.

Before publishing a replacement, the builder checks SQLite integrity, foreign keys, book and passage references, and every span against its source text. These checks establish provenance. They cannot establish whether a predicted label is correct.
