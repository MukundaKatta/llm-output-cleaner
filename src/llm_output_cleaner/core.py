"""Extract code blocks, strip fences, normalize whitespace in LLM output.

Utility functions and :class:`OutputCleaner` for cleaning raw LLM response text.

Example::

    from llm_output_cleaner import OutputCleaner, extract_code_blocks

    raw = '''
    Here is the code:

    ```python
    def hello():
        print("Hello!")
    ```

    And some JSON: {"key": "value"}
    '''

    cleaner = OutputCleaner()
    print(cleaner.clean(raw))

    blocks = extract_code_blocks(raw)
    print(blocks[0].language)  # "python"
    print(blocks[0].content)   # 'def hello():...'
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

# Regex for fenced code blocks: ```lang\ncontent\n```
_FENCE_RE = re.compile(
    r"```(?P<lang>[^\n`]*)\n(?P<content>.*?)```",
    re.DOTALL,
)

# Inline citations like [1], [2], [1,2], [1][2]
_CITATION_RE = re.compile(r"\[\d+(?:,\s*\d+)*\]")

# Multiple blank lines → two newlines
_MULTI_BLANK_RE = re.compile(r"\n{3,}")

# Trailing spaces on a line
_TRAILING_SPACE_RE = re.compile(r"[ \t]+$", re.MULTILINE)


@dataclass
class CodeBlock:
    """A fenced code block extracted from LLM output.

    Attributes:
        language: Language tag (e.g. ``"python"``), or empty string.
        content:  Raw content inside the fence (trailing newline stripped).
    """

    language: str
    content: str

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable dict."""
        return {"language": self.language, "content": self.content}

    def __repr__(self) -> str:
        lines = self.content.count("\n") + 1
        return f"CodeBlock(lang={self.language!r}, lines={lines})"


# ---------------------------------------------------------------------------
# Module-level helpers
# ---------------------------------------------------------------------------


def extract_code_blocks(text: str) -> list[CodeBlock]:
    """Extract all fenced code blocks from *text*.

    Triple-backtick fences are matched.
    Language tags are lowercased and stripped.

    Returns:
        List of :class:`CodeBlock` in document order.  Empty if none found.
    """
    blocks = []
    for m in _FENCE_RE.finditer(text):
        lang = m.group("lang").strip().lower()
        content = m.group("content").rstrip("\n")
        blocks.append(CodeBlock(language=lang, content=content))
    return blocks


def strip_code_fences(text: str) -> str:
    """Remove fenced code block delimiters, keeping the content.

    All triple-backtick wrappers are removed; the code content is preserved
    in place.
    """
    return _FENCE_RE.sub(lambda m: m.group("content").rstrip("\n"), text)


def normalize_whitespace(text: str) -> str:
    """Normalise whitespace in *text*.

    - Collapse 3+ consecutive blank lines to 2 newlines.
    - Strip trailing spaces/tabs from each line.
    - Strip leading/trailing whitespace from the whole string.
    """
    text = _TRAILING_SPACE_RE.sub("", text)
    text = _MULTI_BLANK_RE.sub("\n\n", text)
    return text.strip()


def extract_json(text: str) -> str | None:
    """Find and return the first JSON object or array in *text*.

    Uses brace/bracket counting — no external parser needed.  Returns
    ``None`` if no valid JSON structure is found.
    """
    for start_char, end_char in (("{", "}"), ("[", "]")):
        idx = text.find(start_char)
        if idx == -1:
            continue
        depth = 0
        in_string = False
        escape_next = False
        for i, ch in enumerate(text[idx:], start=idx):
            if escape_next:
                escape_next = False
                continue
            if ch == "\\" and in_string:
                escape_next = True
                continue
            if ch == '"' and not escape_next:
                in_string = not in_string
                continue
            if in_string:
                continue
            if ch == start_char:
                depth += 1
            elif ch == end_char:
                depth -= 1
                if depth == 0:
                    return text[idx : i + 1]
    return None


def strip_inline_citations(text: str) -> str:
    """Remove inline numeric citations like ``[1]``, ``[2,3]`` from *text*."""
    return _CITATION_RE.sub("", text)


# ---------------------------------------------------------------------------
# OutputCleaner
# ---------------------------------------------------------------------------


class OutputCleaner:
    """Composable cleaner for raw LLM response text.

    Args:
        strip_fences:        Remove code fence delimiters (default ``False``).
        normalize:           Normalise whitespace (default ``True``).
        strip_citations:     Remove ``[N]`` inline citations (default ``False``).
    """

    def __init__(
        self,
        *,
        strip_fences: bool = False,
        normalize: bool = True,
        strip_citations: bool = False,
    ) -> None:
        self.strip_fences = strip_fences
        self.normalize = normalize
        self.strip_citations = strip_citations

    def clean(self, text: str) -> str:
        """Apply the configured transformations to *text* and return the result."""
        if self.strip_citations:
            text = strip_inline_citations(text)
        if self.strip_fences:
            text = strip_code_fences(text)
        if self.normalize:
            text = normalize_whitespace(text)
        return text

    def extract_code(self, text: str) -> list[CodeBlock]:
        """Extract all fenced code blocks from *text*."""
        return extract_code_blocks(text)

    def extract_json(self, text: str) -> str | None:
        """Find and return the first JSON structure in *text*."""
        return extract_json(text)

    def __repr__(self) -> str:
        return (
            f"OutputCleaner("
            f"strip_fences={self.strip_fences},"
            f" normalize={self.normalize},"
            f" strip_citations={self.strip_citations})"
        )
