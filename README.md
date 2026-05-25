# llm-output-cleaner

Extract code blocks, strip fences, normalize whitespace, and extract JSON from raw LLM output. Zero dependencies (stdlib `re` only).

## Install

```bash
pip install llm-output-cleaner
```

## Quick start

```python
from llm_output_cleaner import OutputCleaner, extract_code_blocks

raw = """
Here is the solution:

```python
def greet(name):
    return f"Hello, {name}!"
```

And the config: {"model": "claude-opus-4-5", "temperature": 0.7}
"""

# Extract code blocks
blocks = extract_code_blocks(raw)
print(blocks[0].language)  # "python"
print(blocks[0].content)   # "def greet..."

# Full cleaner pipeline
cleaner = OutputCleaner(strip_fences=True, normalize=True)
print(cleaner.clean(raw))

# Extract first JSON structure
from llm_output_cleaner import extract_json
print(extract_json(raw))   # '{"model": "claude-opus-4-5", ...}'
```

## Functions

| Function | Description |
|---|---|
| `extract_code_blocks(text)` | Extract all ` ``` ` fenced blocks → `list[CodeBlock]` |
| `strip_code_fences(text)` | Remove ` ``` ` wrappers, keep content |
| `normalize_whitespace(text)` | Collapse blank lines, strip trailing spaces |
| `extract_json(text)` | Find first JSON object/array → `str \| None` |
| `strip_inline_citations(text)` | Remove `[1]`, `[2,3]` citations |

## `OutputCleaner`

Composable cleaner with configurable options:

```python
cleaner = OutputCleaner(
    strip_fences=False,    # remove ``` wrappers
    normalize=True,        # normalize whitespace
    strip_citations=False, # remove [N] citations
)
text = cleaner.clean(raw)
blocks = cleaner.extract_code(raw)
json_str = cleaner.extract_json(raw)
```

## `CodeBlock`

| Attribute | Description |
|---|---|
| `language` | Language tag (lowercased), or `""` |
| `content` | Code content, trailing newline stripped |

## License

MIT
