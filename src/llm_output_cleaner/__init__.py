"""Extract code blocks, strip fences, normalize whitespace in LLM output."""

from __future__ import annotations

from .core import (
    CodeBlock,
    OutputCleaner,
    extract_code_blocks,
    extract_json,
    normalize_whitespace,
    strip_code_fences,
    strip_inline_citations,
)

__all__ = [
    "CodeBlock",
    "extract_code_blocks",
    "extract_json",
    "normalize_whitespace",
    "strip_code_fences",
    "strip_inline_citations",
    "OutputCleaner",
]
