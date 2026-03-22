"""
Korean Dictionary Models Package

Pydantic models for parsing and working with the Korean Basic Dictionary
(한국어기초사전) data from the National Institute of Korean Language (국립국어원).

Example:
    >>> from korean_dict import KoreanDictionary
    >>> dictionary = KoreanDictionary.from_file('1_5000_20260319.json')
    >>> for entry in dictionary.LexicalResource.entries[:5]:
    ...     print(f"{entry.written_form}: {entry.part_of_speech}")
"""

from korean_dict_models import (
    Feat,
    Equivalent,
    SenseExample,
    Sense,
    Lemma,
    WordForm,
    RelatedForm,
    LexicalEntry,
    Lexicon,
    GlobalInformation,
    LexicalResource,
    KoreanDictionary,
    # Type aliases
    DictionaryEntry,
    WordSense,
    Translation,
)

__all__ = [
    "Feat",
    "Equivalent",
    "SenseExample",
    "Sense",
    "Lemma",
    "WordForm",
    "RelatedForm",
    "LexicalEntry",
    "Lexicon",
    "GlobalInformation",
    "LexicalResource",
    "KoreanDictionary",
    "DictionaryEntry",
    "WordSense",
    "Translation",
]

__version__ = "1.0.0"
