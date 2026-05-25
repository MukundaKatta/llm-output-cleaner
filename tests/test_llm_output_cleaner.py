"""Tests for llm-output-cleaner."""

from __future__ import annotations

from llm_output_cleaner import (
    CodeBlock,
    OutputCleaner,
    extract_code_blocks,
    extract_json,
    normalize_whitespace,
    strip_code_fences,
    strip_inline_citations,
)

# ---------------------------------------------------------------------------
# CodeBlock
# ---------------------------------------------------------------------------


def test_code_block_to_dict():
    b = CodeBlock(language="python", content="print('hi')")
    d = b.to_dict()
    assert d["language"] == "python"
    assert d["content"] == "print('hi')"


def test_code_block_repr():
    b = CodeBlock(language="js", content="const x = 1;\nconst y = 2;")
    r = repr(b)
    assert "js" in r
    assert "2" in r  # 2 lines


# ---------------------------------------------------------------------------
# extract_code_blocks
# ---------------------------------------------------------------------------


def test_extract_single_block():
    text = "Some text\n```python\nprint('hello')\n```\nMore text"
    blocks = extract_code_blocks(text)
    assert len(blocks) == 1
    assert blocks[0].language == "python"
    assert "print('hello')" in blocks[0].content


def test_extract_no_lang():
    text = "```\nhello world\n```"
    blocks = extract_code_blocks(text)
    assert len(blocks) == 1
    assert blocks[0].language == ""
    assert "hello world" in blocks[0].content


def test_extract_multiple_blocks():
    text = "```python\nx = 1\n```\nsome text\n```js\nlet y = 2;\n```"
    blocks = extract_code_blocks(text)
    assert len(blocks) == 2
    assert blocks[0].language == "python"
    assert blocks[1].language == "js"


def test_extract_lang_case_normalised():
    text = "```Python\npass\n```"
    blocks = extract_code_blocks(text)
    assert blocks[0].language == "python"


def test_extract_lang_whitespace_stripped():
    text = "```  python  \npass\n```"
    blocks = extract_code_blocks(text)
    assert blocks[0].language == "python"


def test_extract_no_blocks():
    text = "Just plain text with no code fences."
    assert extract_code_blocks(text) == []


def test_extract_empty_block():
    text = "```\n```"
    blocks = extract_code_blocks(text)
    assert len(blocks) == 1
    assert blocks[0].content == ""


def test_extract_multiline_content():
    text = "```python\ndef foo():\n    return 42\n```"
    blocks = extract_code_blocks(text)
    assert "def foo" in blocks[0].content
    assert "return 42" in blocks[0].content


def test_extract_content_no_trailing_newline():
    text = "```python\nline1\nline2\n```"
    blocks = extract_code_blocks(text)
    assert not blocks[0].content.endswith("\n")


# ---------------------------------------------------------------------------
# strip_code_fences
# ---------------------------------------------------------------------------


def test_strip_fences_single():
    text = "Before\n```python\ncode here\n```\nAfter"
    result = strip_code_fences(text)
    assert "```" not in result
    assert "code here" in result
    assert "Before" in result
    assert "After" in result


def test_strip_fences_no_fences():
    text = "Just plain text"
    assert strip_code_fences(text) == text


def test_strip_fences_multiple():
    text = "```a\nfoo\n```\nmid\n```b\nbar\n```"
    result = strip_code_fences(text)
    assert "```" not in result
    assert "foo" in result
    assert "bar" in result


# ---------------------------------------------------------------------------
# normalize_whitespace
# ---------------------------------------------------------------------------


def test_normalize_strips_ends():
    assert normalize_whitespace("  hello  ") == "hello"


def test_normalize_collapses_blank_lines():
    text = "line1\n\n\n\nline2"
    result = normalize_whitespace(text)
    assert "\n\n\n" not in result
    assert "line1" in result
    assert "line2" in result


def test_normalize_strips_trailing_spaces():
    text = "line one   \nline two  "
    result = normalize_whitespace(text)
    assert "   " not in result


def test_normalize_two_blank_lines_preserved():
    # Two blank lines (three newlines) should be collapsed to two newlines
    text = "a\n\nb"
    result = normalize_whitespace(text)
    assert result == "a\n\nb"


def test_normalize_empty_string():
    assert normalize_whitespace("") == ""


def test_normalize_only_whitespace():
    assert normalize_whitespace("   \n\n  ") == ""


# ---------------------------------------------------------------------------
# extract_json
# ---------------------------------------------------------------------------


def test_extract_json_object():
    text = 'Here is the data: {"key": "value", "num": 42}'
    j = extract_json(text)
    assert j is not None
    assert '"key"' in j


def test_extract_json_array():
    text = "Result: [1, 2, 3]"
    j = extract_json(text)
    assert j is not None
    assert "[1, 2, 3]" in j


def test_extract_json_nested():
    text = 'Nested: {"a": {"b": [1, 2]}}'
    j = extract_json(text)
    assert j is not None
    assert '"b"' in j


def test_extract_json_none_when_absent():
    assert extract_json("no json here") is None


def test_extract_json_string_with_braces():
    # String containing braces should not confuse the extractor
    text = '{"name": "a{b}c"}'
    j = extract_json(text)
    assert j is not None
    assert "a{b}c" in j


def test_extract_json_first_match():
    text = '{"first": 1} trailing {"second": 2}'
    j = extract_json(text)
    assert '"first"' in j
    assert '"second"' not in j


def test_extract_json_empty_object():
    text = "result: {}"
    j = extract_json(text)
    assert j == "{}"


def test_extract_json_empty_array():
    text = "list: []"
    j = extract_json(text)
    assert j == "[]"


# ---------------------------------------------------------------------------
# strip_inline_citations
# ---------------------------------------------------------------------------


def test_strip_single_citation():
    text = "This fact [1] is true."
    assert "[1]" not in strip_inline_citations(text)


def test_strip_multiple_citations():
    text = "See [1] and [2] and [3]."
    result = strip_inline_citations(text)
    assert "[1]" not in result
    assert "[2]" not in result
    assert "[3]" not in result


def test_strip_multi_number_citation():
    text = "Combined [1,2] reference."
    result = strip_inline_citations(text)
    assert "[1,2]" not in result


def test_strip_no_citations():
    text = "No citations here."
    assert strip_inline_citations(text) == text


def test_strip_preserves_other_brackets():
    text = "List [a, b, c] and citation [1]."
    result = strip_inline_citations(text)
    assert "[a, b, c]" in result
    assert "[1]" not in result


# ---------------------------------------------------------------------------
# OutputCleaner
# ---------------------------------------------------------------------------


def test_cleaner_defaults():
    cleaner = OutputCleaner()
    assert not cleaner.strip_fences
    assert cleaner.normalize
    assert not cleaner.strip_citations


def test_cleaner_clean_normalize():
    cleaner = OutputCleaner()
    result = cleaner.clean("  hello  \n\n\n\nworld  ")
    assert result == "hello\n\nworld"


def test_cleaner_strip_fences():
    cleaner = OutputCleaner(strip_fences=True)
    text = "```python\ncode\n```"
    result = cleaner.clean(text)
    assert "```" not in result
    assert "code" in result


def test_cleaner_strip_citations():
    cleaner = OutputCleaner(strip_citations=True)
    result = cleaner.clean("fact [1] here")
    assert "[1]" not in result


def test_cleaner_no_normalize():
    cleaner = OutputCleaner(normalize=False)
    text = "   spaces   "
    assert cleaner.clean(text) == "   spaces   "


def test_cleaner_extract_code():
    cleaner = OutputCleaner()
    text = "```js\nconsole.log('hi');\n```"
    blocks = cleaner.extract_code(text)
    assert len(blocks) == 1
    assert blocks[0].language == "js"


def test_cleaner_extract_json():
    cleaner = OutputCleaner()
    text = 'response: {"status": "ok"}'
    j = cleaner.extract_json(text)
    assert j is not None
    assert "ok" in j


def test_cleaner_repr():
    cleaner = OutputCleaner(strip_fences=True)
    r = repr(cleaner)
    assert "OutputCleaner" in r
    assert "True" in r
