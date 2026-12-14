"""Compatibility imports for the combined 0.1 evidence engine."""
from .shared.paths import ROOT
from .runtime.paths import BM25_DIR, INDEXES, RUNS
from .runtime.book_catalog import DEFAULT_MODEL, greeting, is_hello
from .runtime.ollama_api import LocalAPI
from .runtime.search import LEXICAL_VERSION, normalized, terms
from applications.research.evidence.index import (
    DOCUMENT_HASHES, ENGINE_VERSION, EvidenceIndex, incremental_passages,
    latest_book_datasets, load_rows,
)
from .runtime.book_engine import (
    CHECK_SCHEMA, EvidenceClient, contextual_answer, draft_schema,
    quote_candidates, source_attribution, unpack_draft, validate_claims,
)
