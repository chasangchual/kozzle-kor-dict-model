"""
Korean Dictionary Models Package

Pydantic-XML models for parsing and working with the Korean Basic Dictionary
(한국어기초사전) XML data from the National Institute of Korean Language (국립국어원).

Example:
    >>> from korean_dict import KoreanDictionary
    >>> dictionary = KoreanDictionary.from_xml_file('1_5000_20260319.xml')
    >>> for entry in dictionary.entries[:5]:
    ...     print(f"{entry.written_form}: {entry.part_of_speech}")
"""

from .korean_dict_models import (
    # Utility functions
    sanitize_xml,
    sanitize_xml_file,
    # Core feature model
    Feat,
    # Translation and examples
    Equivalent,
    SenseExample,
    SenseRelation,
    Multimedia,
    # Word sense
    Sense,
    # Word forms
    Lemma,
    WordForm,
    FormRepresentation,
    RelatedForm,
    # Entry and lexicon
    LexicalEntry,
    Lexicon,
    # Global metadata
    GlobalInformation,
    # Root models
    LexicalResource,
    KoreanDictionary,
    # Type aliases
    DictionaryEntry,
    WordSense,
    Translation,
)

__all__ = [
    # Utility functions
    "sanitize_xml",
    "sanitize_xml_file",
    # Core feature model
    "Feat",
    # Translation and examples
    "Equivalent",
    "SenseExample",
    "SenseRelation",
    "Multimedia",
    # Word sense
    "Sense",
    # Word forms
    "Lemma",
    "WordForm",
    "FormRepresentation",
    "RelatedForm",
    # Entry and lexicon
    "LexicalEntry",
    "Lexicon",
    # Global metadata
    "GlobalInformation",
    # Root models
    "LexicalResource",
    "KoreanDictionary",
    # Type aliases
    "DictionaryEntry",
    "WordSense",
    "Translation",
]

__version__ = "2.0.0"
