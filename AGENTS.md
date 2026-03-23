# AGENTS.md

This file provides guidance for AI agents working with this codebase.

## Project Overview

**korean-dict** is a Python library providing Pydantic-XML models for parsing the Korean Basic Dictionary (한국어기초사전) XML data from the National Institute of Korean Language (국립국어원).

## Tech Stack

- **Python**: 3.10+
- **Pydantic**: 2.0+ (data validation)
- **pydantic-xml**: 2.0+ (XML parsing with Pydantic)
- **Package Manager**: uv
- **Build System**: hatchling
- **Linting**: ruff
- **Type Checking**: mypy
- **Testing**: pytest

## Project Structure

```
korean_dict/
├── __init__.py              # Package exports
├── korean_dict_models.py    # Main Pydantic-XML models
├── example.py               # Usage examples
├── pyproject.toml           # Project configuration (uv/pip)
├── README.md                # User documentation
├── AGENTS.md                # This file
└── tests/                   # Test files (if present)
```

## Key Files

### `korean_dict_models.py`

Contains all Pydantic-XML models for parsing the dictionary XML:

| Model | Description |
|-------|-------------|
| `KoreanDictionary` | Main entry point, loads XML files |
| `LexicalResource` | Root XML element |
| `LexicalEntry` | Single dictionary entry |
| `Sense` | Word meaning/definition |
| `Equivalent` | Translation in another language |
| `SenseExample` | Usage example |
| `SenseRelation` | Antonym/synonym relations |
| `WordForm` | Pronunciation/conjugation |
| `FormRepresentation` | Abbreviated forms |
| `RelatedForm` | Derived/compound words |
| `Multimedia` | Images/media |
| `Lemma` | Headword |
| `Feat` | Attribute-value pair |

### `__init__.py`

Exports all public models. When adding new models, update both the imports and `__all__` list.

### `pyproject.toml`

Project configuration for uv/pip. Contains:
- Dependencies
- Dev dependencies
- Build configuration
- Tool configurations (ruff, mypy, pytest)

## Development Commands

```bash
# Install dependencies
uv sync

# Install with dev dependencies
uv sync --dev

# Run the example
uv run python example.py

# Run tests
uv run pytest

# Run type checking
uv run mypy korean_dict_models.py

# Run linter
uv run ruff check .

# Format code
uv run ruff format .
```

## XML Data Structure

The models parse XML in this structure:

```xml
<LexicalResource dtdVersion="16">
  <GlobalInformation>
    <feat att="label" val="한국어기초사전 - 국립국어원 제공" />
    <feat att="creationDate" val="2026/03/19 12:36:15" />
  </GlobalInformation>
  <Lexicon>
    <feat att="language" val="kor" />
    <LexicalEntry att="id" val="27733">
      <feat att="partOfSpeech" val="명사" />
      <Lemma>
        <feat att="writtenForm" val="가" />
      </Lemma>
      <Sense att="id" val="1">
        <feat att="definition" val="..." />
        <Equivalent>
          <feat att="language" val="영어" />
          <feat att="lemma" val="edge" />
        </Equivalent>
      </Sense>
    </LexicalEntry>
  </Lexicon>
</LexicalResource>
```

## Coding Conventions

1. **Model naming**: Use PascalCase matching XML element names
2. **Property naming**: Use snake_case for Python properties
3. **XML attributes**: Use `attr(name="...")` from pydantic-xml
4. **XML elements**: Use `element(tag="...")` from pydantic-xml
5. **Optional fields**: Always provide defaults for optional elements
6. **Helper properties**: Add convenient accessors for common attribute lookups

## Adding New Features

### Adding a new model

1. Define the model class inheriting from `BaseXmlModel`
2. Set the `tag` parameter to match XML element name
3. Define attributes with `attr()` and child elements with `element()`
4. Add helper properties for common attribute lookups
5. Export from `__init__.py`
6. Document in README.md

Example:
```python
class NewElement(BaseXmlModel, tag="NewElement"):
    att: Optional[str] = attr(name="att", default=None)
    val: Optional[str] = attr(name="val", default=None)
    feat: list[Feat] = element(tag="feat", default=[])

    @property
    def some_value(self) -> Optional[str]:
        for f in self.feat:
            if f.att == "someAttribute":
                return f.val
        return None
```

### Adding a new search method

Add to `KoreanDictionary` or `LexicalResource`:
```python
def search_by_something(self, value: str) -> list[LexicalEntry]:
    return [entry for entry in self.entries if entry.something == value]
```

## Testing Guidelines

- Test XML parsing with sample XML snippets
- Test property accessors return correct values
- Test search methods find correct entries
- Test edge cases (missing attributes, empty lists)

## Common Tasks

### Parse an XML file
```python
from korean_dict import KoreanDictionary
dictionary = KoreanDictionary.from_xml_file("path/to/file.xml")
```

### Access entries
```python
entries = dictionary.entries
entry = dictionary.get_entry_by_id("27733")
results = dictionary.search_by_word("가")
```

### Get translations
```python
for sense in entry.senses:
    english = sense.get_equivalent("영어")
    if english:
        print(english["lemma"])
```

## Data Source

XML data files come from: https://krdict.korean.go.kr/openApi/openApiInfo

The DTD specification is at: https://krdict.korean.go.kr/dtd/DTD_LMF_REV_16.dtd
