# AGENTS.md

Guidance for AI coding agents working with this codebase.

## Project Overview

**korean-dict** is a Python library providing Pydantic-XML models for parsing the Korean Basic Dictionary (한국어기초사전) XML data from the National Institute of Korean Language (국립국어원).

## Tech Stack

- **Python**: 3.10+ (supports 3.10, 3.11, 3.12, 3.13)
- **Pydantic**: 2.0+ (data validation)
- **pydantic-xml**: 2.0+ (XML parsing with Pydantic)
- **Package Manager**: uv
- **Build System**: hatchling
- **Linting/Formatting**: ruff
- **Type Checking**: mypy (strict mode)
- **Testing**: pytest with pytest-cov

## Build/Lint/Test Commands

```bash
# Install dependencies
uv sync

# Install with dev dependencies
uv sync --dev

# Run all tests
uv run pytest

# Run a single test file
uv run pytest tests/test_models.py

# Run a single test function
uv run pytest tests/test_models.py::test_function_name

# Run tests with coverage
uv run pytest --cov=. --cov-report=term-missing

# Type checking
uv run mypy korean_dict_models.py
uv run mypy .

# Lint check
uv run ruff check .

# Lint and auto-fix
uv run ruff check . --fix

# Format code
uv run ruff format .

# Format check (no changes)
uv run ruff format . --check

# Run the example
uv run python example.py
```

## Code Style Guidelines

### Imports
Order: 1) Standard library, 2) Third-party, 3) Local (ruff `I` enforces this)

```python
from __future__ import annotations
from typing import Iterator, Optional
from pydantic_xml import BaseXmlModel, attr, element
from .korean_dict_models import Feat
```

### Formatting
- **Line length**: 100 characters max
- **Quotes**: Double quotes for strings
- Run `uv run ruff format .` before committing

### Type Annotations
All functions must have type annotations (mypy `disallow_untyped_defs`):

```python
def search_by_word(self, word: str) -> list[LexicalEntry]:
    return [e for e in self.entries if e.written_form == word]
```

Use `Optional[T]` for nullable types. Prefer `list[T]` over `List[T]` (Python 3.10+).

### Naming Conventions

| Type | Convention | Example |
|------|------------|---------|
| Classes/Models | PascalCase (match XML tag) | `LexicalEntry`, `SenseExample` |
| Functions/Methods | snake_case | `get_entry_by_id`, `search_by_word` |
| Properties | snake_case | `written_form`, `part_of_speech` |
| Constants | UPPER_SNAKE_CASE | `DEFAULT_LANGUAGE` |
| Private | Leading underscore | `_parse_feat` |

### Pydantic-XML Model Pattern

```python
class NewElement(BaseXmlModel, tag="NewElement"):
    """Description of what this element represents.
    
    XML: <NewElement att="..." val="..."><feat att="..." val="..."/></NewElement>
    """
    att: Optional[str] = attr(name="att", default=None)
    val: Optional[str] = attr(name="val", default=None)
    feat: list[Feat] = element(tag="feat", default=[])
    
    @property
    def some_value(self) -> Optional[str]:
        """Get value from feat with specific attribute."""
        for f in self.feat:
            if f.att == "someAttribute":
                return f.val
        return None
```

### Error Handling

- Return `None` for missing optional data rather than raising exceptions
- Use `Optional[T]` return types for lookups that may fail

### Documentation

- All public classes and methods must have docstrings
- Include XML structure examples in model docstrings

## Project Structure

```
├── __init__.py              # Package exports and __all__
├── korean_dict_models.py    # All Pydantic-XML models
├── example.py               # Usage examples
├── pyproject.toml           # Project config (uv, ruff, mypy, pytest)
├── tests/                   # Test files
└── README.md                # User documentation
```

## Adding New Models

1. Define model in `korean_dict_models.py` inheriting from `BaseXmlModel`
2. Set `tag` parameter to match XML element name
3. Add helper properties for common feat lookups
4. Export from `__init__.py` (both import and `__all__`)
5. Add tests in `tests/`
6. Document in README.md if user-facing

## Ruff Rules Enforced

`E`, `W` (pycodestyle), `F` (Pyflakes), `I` (isort), `B` (bugbear), `C4` (comprehensions), `UP` (pyupgrade), `ARG` (unused args), `SIM` (simplify)

Ignored: `E501` (line length handled by formatter), `B008` (function calls in defaults - needed for pydantic)

## Data Source

XML files from: https://krdict.korean.go.kr/openApi/openApiInfo
DTD spec: https://krdict.korean.go.kr/dtd/DTD_LMF_REV_16.dtd
