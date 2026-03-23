# Korean Dictionary Models (한국어기초사전 모델)

Pydantic-XML models for parsing and working with the **Korean Basic Dictionary (한국어기초사전)** XML data from the National Institute of Korean Language (국립국어원).

## Features

- Full Pydantic-XML model coverage for the Korean Basic Dictionary XML format
- Type-safe access to dictionary entries, senses, translations, and examples
- Convenient property accessors and search methods
- Support for all 11 translation languages (English, Japanese, Chinese, etc.)
- Access to pronunciation, audio URLs, conjugations, and multimedia

## Installation

### Using uv (recommended)

```bash
uv add korean-dict
```

### Using pip

```bash
pip install korean-dict
```

### From source

```bash
git clone https://github.com/sangchual/korean-dict.git
cd korean-dict
uv sync
```

## Quick Start

```python
from korean_dict import KoreanDictionary

# Load the dictionary from XML file
dictionary = KoreanDictionary.from_xml_file("1_5000_20260319.xml")

# Print basic info
print(f"Dictionary: {dictionary.label}")
print(f"Total entries: {len(dictionary)}")

# Search for a word
for entry in dictionary.search_by_word("가"):
    print(f"{entry.written_form} ({entry.part_of_speech})")
    for sense in entry.senses:
        print(f"  - {sense.definition}")
        
        # Get English translation
        english = sense.get_equivalent("영어")
        if english:
            print(f"    EN: {english['lemma']}")
```

## Data Source

The XML data can be obtained from the [Korean Basic Dictionary Open API](https://krdict.korean.go.kr/openApi/openApiInfo).

## Model Reference

### XML Structure Overview

```
LexicalResource (root)
├── GlobalInformation
│   └── feat (label, creationDate, languageCoding)
└── Lexicon
    ├── feat (language)
    └── LexicalEntry[] 
        ├── feat (homonym_number, lexicalUnit, partOfSpeech, origin, vocabularyLevel, ...)
        ├── Lemma
        │   └── feat (writtenForm)
        ├── WordForm[]
        │   ├── feat (type, writtenForm, pronunciation, sound)
        │   └── FormRepresentation[]
        │       └── feat (type, writtenForm, pronunciation)
        ├── RelatedForm[]
        │   └── feat (type, id, writtenForm)
        └── Sense[]
            ├── feat (definition, annotation)
            ├── Multimedia[]
            │   └── feat (type, label, url)
            ├── SenseExample[]
            │   └── feat (type, example)
            ├── SenseRelation[]
            │   └── feat (type, id, lemma, homonymNumber)
            └── Equivalent[]
                └── feat (language, lemma, definition)
```

---

## Models

### `KoreanDictionary`

The main entry point for loading and working with the dictionary.

```python
from korean_dict import KoreanDictionary

# Load from file
dictionary = KoreanDictionary.from_xml_file("dictionary.xml")

# Load from string
dictionary = KoreanDictionary.from_xml_string(xml_content)
```

#### Properties

| Property | Type | Description |
|----------|------|-------------|
| `entries` | `list[LexicalEntry]` | All dictionary entries |
| `label` | `str \| None` | Dictionary name/label |
| `creation_date` | `str \| None` | Creation date |
| `dtd_version` | `str \| None` | DTD version |
| `lexicon` | `Lexicon` | The lexicon containing entries |
| `global_information` | `GlobalInformation` | Metadata |

#### Methods

| Method | Returns | Description |
|--------|---------|-------------|
| `from_xml_file(path)` | `KoreanDictionary` | Load from XML file |
| `from_xml_string(xml)` | `KoreanDictionary` | Load from XML string |
| `get_entry_by_id(id)` | `LexicalEntry \| None` | Find entry by ID |
| `search_by_word(word)` | `list[LexicalEntry]` | Search by written form (exact match) |
| `search_by_part_of_speech(pos)` | `list[LexicalEntry]` | Search by part of speech |
| `search_by_level(level)` | `list[LexicalEntry]` | Search by vocabulary level |

#### Iteration Support

```python
# Get count
print(len(dictionary))

# Iterate over entries
for entry in dictionary:
    print(entry.written_form)
```

---

### `LexicalEntry`

Represents a single dictionary entry (word or morpheme).

```python
entry = dictionary.get_entry_by_id("27733")
print(f"{entry.written_form}: {entry.part_of_speech}")
```

#### Properties

| Property | Type | Description |
|----------|------|-------------|
| `entry_id` | `str \| None` | Unique entry ID |
| `written_form` | `str \| None` | The word/headword |
| `homonym_number` | `str \| None` | Homonym number (1, 2, ...) |
| `lexical_unit` | `str \| None` | Lexical unit type (단어, 구, ...) |
| `part_of_speech` | `str \| None` | Part of speech (명사, 동사, ...) |
| `vocabulary_level` | `str \| None` | Level (초급, 중급, 고급) |
| `origin` | `str \| None` | Word origin (e.g., Chinese characters) |
| `semantic_category` | `str \| None` | Semantic category |
| `subject_category` | `str \| None` | Subject category |
| `annotation` | `str \| None` | Usage notes |
| `pronunciation` | `str \| None` | Primary pronunciation |
| `sound_url` | `str \| None` | Audio URL |
| `senses` | `list[Sense]` | Word meanings |
| `word_forms` | `list[WordForm]` | Pronunciations and conjugations |
| `related_forms` | `list[RelatedForm]` | Related/derived words |
| `lemma` | `Lemma` | The lemma object |
| `feat` | `list[Feat]` | Raw feature list |

#### Methods

| Method | Returns | Description |
|--------|---------|-------------|
| `get_conjugations()` | `list[WordForm]` | Get verb/adjective conjugations |

#### Part of Speech Values (품사)

| Korean | English |
|--------|---------|
| 명사 | Noun |
| 동사 | Verb |
| 형용사 | Adjective |
| 부사 | Adverb |
| 관형사 | Determiner |
| 감탄사 | Interjection |
| 조사 | Particle |
| 접사 | Affix |
| 의존 명사 | Bound noun |
| 보조 동사 | Auxiliary verb |
| 보조 형용사 | Auxiliary adjective |
| 대명사 | Pronoun |
| 수사 | Numeral |
| 어미 | Ending |

#### Vocabulary Levels (어휘 등급)

| Korean | English | CEFR Equivalent |
|--------|---------|-----------------|
| 초급 | Beginner | A1-A2 |
| 중급 | Intermediate | B1-B2 |
| 고급 | Advanced | C1-C2 |

---

### `Sense`

Represents a specific meaning/definition of a word.

```python
for sense in entry.senses:
    print(f"Definition: {sense.definition}")
    print(f"Annotation: {sense.annotation}")
```

#### Properties

| Property | Type | Description |
|----------|------|-------------|
| `sense_id` | `str \| None` | Sense ID (1, 2, 3, ...) |
| `definition` | `str \| None` | Korean definition |
| `annotation` | `str \| None` | Usage notes |
| `equivalents` | `list[Equivalent]` | Translations |
| `sense_examples` | `list[SenseExample]` | Usage examples |
| `sense_relations` | `list[SenseRelation]` | Related senses (antonyms, etc.) |
| `multimedia` | `list[Multimedia]` | Images and media |
| `feat` | `list[Feat]` | Raw feature list |

#### Methods

| Method | Returns | Description |
|--------|---------|-------------|
| `get_equivalent(lang)` | `dict \| None` | Get translation for language |
| `get_antonym()` | `SenseRelation \| None` | Get antonym if available |
| `get_synonym()` | `SenseRelation \| None` | Get synonym if available |

#### Getting Translations

```python
# Get English translation
english = sense.get_equivalent("영어")
if english:
    print(f"Lemma: {english['lemma']}")
    print(f"Definition: {english['definition']}")
```

#### Supported Languages (언어)

| Korean Name | Language |
|-------------|----------|
| 영어 | English |
| 일본어 | Japanese |
| 중국어 | Chinese |
| 프랑스어 | French |
| 스페인어 | Spanish |
| 러시아어 | Russian |
| 아랍어 | Arabic |
| 몽골어 | Mongolian |
| 베트남어 | Vietnamese |
| 타이어 | Thai |
| 인도네시아어 | Indonesian |

---

### `Equivalent`

Translation of a word sense in another language.

```python
for equiv in sense.equivalents:
    print(f"{equiv.language}: {equiv.lemma}")
    print(f"  Definition: {equiv.definition}")
```

#### Properties

| Property | Type | Description |
|----------|------|-------------|
| `language` | `str \| None` | Language name in Korean |
| `lemma` | `str \| None` | Translated word |
| `definition` | `str \| None` | Definition in that language |

---

### `SenseExample`

Example usage of a word sense.

```python
for example in sense.sense_examples:
    print(f"Type: {example.example_type}")
    print(f"Example: {example.example}")
    # For dialogues, there may be multiple examples
    for ex in example.examples:
        print(f"  - {ex}")
```

#### Properties

| Property | Type | Description |
|----------|------|-------------|
| `example_type` | `str \| None` | Type of example |
| `example` | `str \| None` | First example text |
| `examples` | `list[str]` | All example texts (for dialogues) |

#### Example Types (예문 유형)

| Korean | English |
|--------|---------|
| 구 | Phrase |
| 문장 | Sentence |
| 대화 | Dialogue |

---

### `SenseRelation`

Relationship to another word sense (antonym, synonym, etc.).

```python
antonym = sense.get_antonym()
if antonym:
    print(f"Antonym: {antonym.related_lemma} (ID: {antonym.related_id})")
```

#### Properties

| Property | Type | Description |
|----------|------|-------------|
| `relation_type` | `str \| None` | Type of relation |
| `related_id` | `str \| None` | ID of related entry |
| `related_lemma` | `str \| None` | Related word |
| `homonym_number` | `str \| None` | Homonym number |

#### Relation Types (관계 유형)

| Korean | English |
|--------|---------|
| 반대말 | Antonym |
| 비슷한말 | Synonym |

---

### `WordForm`

Pronunciation and conjugation information.

```python
for wf in entry.word_forms:
    if wf.form_type == "발음":
        print(f"Pronunciation: {wf.pronunciation}")
        print(f"Audio: {wf.sound_url}")
    elif wf.form_type == "활용":
        print(f"Conjugation: {wf.written_form}")
```

#### Properties

| Property | Type | Description |
|----------|------|-------------|
| `form_type` | `str \| None` | Form type (발음, 활용) |
| `written_form` | `str \| None` | Written form |
| `pronunciation` | `str \| None` | Pronunciation |
| `sound_url` | `str \| None` | Audio URL |
| `form_representations` | `list[FormRepresentation]` | Alternative forms |

#### Form Types (형태 유형)

| Korean | English |
|--------|---------|
| 발음 | Pronunciation |
| 활용 | Conjugation |

---

### `FormRepresentation`

Alternative form representation (e.g., abbreviations).

```python
for wf in entry.word_forms:
    for fr in wf.form_representations:
        print(f"Type: {fr.form_type}")
        print(f"Form: {fr.written_form}")
```

#### Properties

| Property | Type | Description |
|----------|------|-------------|
| `form_type` | `str \| None` | Type (e.g., 준말/abbreviation) |
| `written_form` | `str \| None` | Written form |
| `pronunciation` | `str \| None` | Pronunciation |

---

### `RelatedForm`

Related or derived words.

```python
for rf in entry.related_forms:
    print(f"Type: {rf.relation_type}")
    print(f"Word: {rf.written_form} (ID: {rf.related_id})")
```

#### Properties

| Property | Type | Description |
|----------|------|-------------|
| `relation_type` | `str \| None` | Type of relation |
| `related_id` | `str \| None` | ID of related entry |
| `written_form` | `str \| None` | Related word |

#### Relation Types (관계 유형)

| Korean | English |
|--------|---------|
| 파생어 | Derivative |
| 합성어 | Compound |

---

### `Multimedia`

Images and other media associated with a sense.

```python
for mm in sense.multimedia:
    print(f"Type: {mm.media_type}")
    print(f"Label: {mm.label}")
    print(f"URL: {mm.url}")
```

#### Properties

| Property | Type | Description |
|----------|------|-------------|
| `media_type` | `str \| None` | Media type (사진, etc.) |
| `label` | `str \| None` | Media label |
| `url` | `str \| None` | Media URL |

---

### `Lemma`

The headword/lemma of an entry.

```python
print(entry.lemma.written_form)
```

#### Properties

| Property | Type | Description |
|----------|------|-------------|
| `written_form` | `str \| None` | The word |

---

### `Feat`

Low-level attribute-value pair used throughout the XML.

```python
for f in entry.feat:
    print(f"{f.att}: {f.val}")
```

#### Properties

| Property | Type | Description |
|----------|------|-------------|
| `att` | `str` | Attribute name |
| `val` | `str` | Attribute value |

---

## Complete Example

```python
from korean_dict import KoreanDictionary

# Load dictionary
dictionary = KoreanDictionary.from_xml_file("1_5000_20260319.xml")

print(f"Dictionary: {dictionary.label}")
print(f"Created: {dictionary.creation_date}")
print(f"Total entries: {len(dictionary)}")
print()

# Search for a word with multiple homonyms
results = dictionary.search_by_word("가")
print(f"Found {len(results)} entries for '가':")

for entry in results:
    print(f"\n{'='*50}")
    print(f"Entry ID: {entry.entry_id}")
    print(f"Word: {entry.written_form}")
    print(f"Homonym #: {entry.homonym_number}")
    print(f"Part of Speech: {entry.part_of_speech}")
    print(f"Level: {entry.vocabulary_level}")
    
    if entry.origin:
        print(f"Origin: {entry.origin}")
    if entry.pronunciation:
        print(f"Pronunciation: {entry.pronunciation}")
    if entry.semantic_category:
        print(f"Category: {entry.semantic_category}")
    
    for i, sense in enumerate(entry.senses, 1):
        print(f"\n  Sense {i}: {sense.definition}")
        
        if sense.annotation:
            print(f"    Note: {sense.annotation}")
        
        # English translation
        en = sense.get_equivalent("영어")
        if en:
            print(f"    English: {en.get('lemma')}")
            print(f"    EN Def: {en.get('definition')}")
        
        # Antonym
        antonym = sense.get_antonym()
        if antonym:
            print(f"    Antonym: {antonym.related_lemma}")
        
        # Examples (first 2)
        for ex in sense.sense_examples[:2]:
            print(f"    Example ({ex.example_type}): {ex.example}")
        
        # Images
        for mm in sense.multimedia:
            print(f"    Image: {mm.label} - {mm.url}")
    
    # Related forms
    if entry.related_forms:
        print(f"\n  Related forms:")
        for rf in entry.related_forms:
            print(f"    - {rf.relation_type}: {rf.written_form}")
    
    # Conjugations
    conjugations = entry.get_conjugations()
    if conjugations:
        print(f"\n  Conjugations:")
        for conj in conjugations[:3]:
            print(f"    - {conj.written_form}")
```

## Development

### Setup

```bash
# Clone repository
git clone https://github.com/sangchual/korean-dict.git
cd korean-dict

# Install dependencies with uv
uv sync --dev

# Run tests
uv run pytest

# Run type checking
uv run mypy korean_dict_models.py

# Run linter
uv run ruff check .
```

### Project Structure

```
korean_dict/
├── __init__.py              # Package exports
├── korean_dict_models.py    # Pydantic-XML models
├── example.py               # Usage examples
├── pyproject.toml           # Project configuration
├── README.md                # This file
└── tests/                   # Test files
    └── ...
```

## License

MIT License

## Acknowledgments

- Data source: [Korean Basic Dictionary (한국어기초사전)](https://krdict.korean.go.kr/)
- Provided by: National Institute of Korean Language (국립국어원)
