"""
Korean Dictionary Models

Pydantic models for representing the Korean Basic Dictionary (한국어기초사전) JSON structure.
These models can be used to parse and validate the dictionary data from the National Institute
of Korean Language (국립국어원).

Usage:
    from korean_dict_models import LexicalResource
    import json

    with open('1_5000_20260319.json', 'r', encoding='utf-8') as f:
        data = json.load(f)

    resource = LexicalResource.model_validate(data['LexicalResource'])
"""

from __future__ import annotations
from typing import Optional, Union
from pydantic import BaseModel, Field


class Feat(BaseModel):
    """
    Feature attribute-value pair.
    Used throughout the dictionary to represent various properties.
    """

    att: str = Field(
        ..., description="Attribute name (e.g., 'language', 'lemma', 'definition')"
    )
    val: str = Field(..., description="Attribute value")


class Equivalent(BaseModel):
    """
    Translation equivalent in another language.
    Contains language, lemma (translated word), and definition in that language.
    """

    feat: list[Feat] = Field(
        default_factory=list,
        description="List of features (language, lemma, definition)",
    )


class SenseExample(BaseModel):
    """
    Example usage of a word sense.
    Contains type (구/phrase, 문장/sentence, 대화/dialogue) and example text.
    """

    feat: list[Feat] = Field(
        default_factory=list, description="List of features (type, example)"
    )


class Sense(BaseModel):
    """
    A specific meaning/sense of a lexical entry.
    Contains definition, equivalents in other languages, and usage examples.
    """

    att: Optional[str] = Field(
        default=None, description="Attribute type (usually 'id')"
    )
    val: Optional[str] = Field(default=None, description="Sense ID")
    feat: Union[Feat, list[Feat], None] = Field(
        default=None, description="Definition and annotations"
    )
    Equivalent: Optional[list[Equivalent]] = Field(
        default=None, description="Translations in other languages"
    )
    SenseExample: Optional[list[SenseExample]] = Field(
        default=None, description="Usage examples"
    )

    @property
    def definition(self) -> Optional[str]:
        """Extract the Korean definition from feat."""
        if self.feat is None:
            return None
        feats = [self.feat] if isinstance(self.feat, Feat) else self.feat
        for f in feats:
            if f.att == "definition":
                return f.val
        return None

    @property
    def annotation(self) -> Optional[str]:
        """Extract annotation from feat if available."""
        if self.feat is None:
            return None
        feats = [self.feat] if isinstance(self.feat, Feat) else self.feat
        for f in feats:
            if f.att == "annotation":
                return f.val
        return None

    def get_equivalent(self, language: str) -> Optional[dict[str, str]]:
        """
        Get the translation for a specific language.

        Args:
            language: Language name in Korean (e.g., '영어', '일본어', '중국어')

        Returns:
            Dictionary with 'lemma' and 'definition' keys, or None if not found.
        """
        if not self.Equivalent:
            return None
        for equiv in self.Equivalent:
            lang_match = False
            result = {}
            for f in equiv.feat:
                if f.att == "language" and f.val == language:
                    lang_match = True
                elif f.att == "lemma":
                    result["lemma"] = f.val
                elif f.att == "definition":
                    result["definition"] = f.val
            if lang_match and result:
                return result
        return None


class Lemma(BaseModel):
    """
    The headword/lemma of a lexical entry.
    Contains the written form of the word.
    """

    feat: Union[Feat, list[Feat]] = Field(..., description="Written form feature")

    @property
    def written_form(self) -> Optional[str]:
        """Extract the written form of the lemma."""
        feats = [self.feat] if isinstance(self.feat, Feat) else self.feat
        for f in feats:
            if f.att == "writtenForm":
                return f.val
        return None


class WordForm(BaseModel):
    """
    Pronunciation and audio information for a word.
    Contains pronunciation type, phonetic representation, and audio URL.
    """

    feat: list[Feat] = Field(default_factory=list, description="Pronunciation features")

    @property
    def pronunciation(self) -> Optional[str]:
        """Extract the pronunciation."""
        for f in self.feat:
            if f.att == "pronunciation":
                return f.val
        return None

    @property
    def sound_url(self) -> Optional[str]:
        """Extract the audio URL."""
        for f in self.feat:
            if f.att == "sound":
                return f.val
        return None


class RelatedForm(BaseModel):
    """
    Related word forms (e.g., derived words, compound words).
    Contains relationship type, ID, and written form.
    """

    feat: list[Feat] = Field(default_factory=list, description="Related form features")

    @property
    def relation_type(self) -> Optional[str]:
        """Extract the type of relation (e.g., 파생어/derivative)."""
        for f in self.feat:
            if f.att == "type":
                return f.val
        return None

    @property
    def related_id(self) -> Optional[str]:
        """Extract the ID of the related entry."""
        for f in self.feat:
            if f.att == "id":
                return f.val
        return None

    @property
    def written_form(self) -> Optional[str]:
        """Extract the written form of the related word."""
        for f in self.feat:
            if f.att == "writtenForm":
                return f.val
        return None


class LexicalEntry(BaseModel):
    """
    A dictionary entry representing a word or morpheme.
    Contains the lemma, senses, word forms, and metadata.
    """

    att: Optional[str] = Field(
        default=None, description="Attribute type (usually 'id')"
    )
    val: Optional[str] = Field(default=None, description="Entry ID")
    feat: list[Feat] = Field(
        default_factory=list, description="Entry metadata features"
    )
    Lemma: Lemma = Field(..., description="The headword/lemma")
    Sense: Union[Sense, list[Sense], None] = Field(
        default=None, description="Word senses/meanings"
    )
    WordForm: Optional[WordForm] = Field(
        default=None, description="Pronunciation information"
    )
    RelatedForm: Union[RelatedForm, list[RelatedForm], None] = Field(
        default=None, description="Related words"
    )

    @property
    def entry_id(self) -> Optional[str]:
        """Get the entry ID."""
        return self.val

    @property
    def written_form(self) -> Optional[str]:
        """Get the written form of the word."""
        return self.Lemma.written_form

    @property
    def homonym_number(self) -> Optional[str]:
        """Get the homonym number if this word has homonyms."""
        for f in self.feat:
            if f.att == "homonym_number":
                return f.val
        return None

    @property
    def lexical_unit(self) -> Optional[str]:
        """Get the lexical unit type (단어/word, etc.)."""
        for f in self.feat:
            if f.att == "lexicalUnit":
                return f.val
        return None

    @property
    def part_of_speech(self) -> Optional[str]:
        """Get the part of speech (명사/noun, 동사/verb, etc.)."""
        for f in self.feat:
            if f.att == "partOfSpeech":
                return f.val
        return None

    @property
    def vocabulary_level(self) -> Optional[str]:
        """Get the vocabulary level (초급/beginner, 중급/intermediate, 고급/advanced)."""
        for f in self.feat:
            if f.att == "vocabularyLevel":
                return f.val
        return None

    @property
    def origin(self) -> Optional[str]:
        """Get the word origin (e.g., Chinese characters)."""
        for f in self.feat:
            if f.att == "origin":
                return f.val
        return None

    @property
    def semantic_category(self) -> Optional[str]:
        """Get the semantic category."""
        for f in self.feat:
            if f.att == "semanticCategory":
                return f.val
        return None

    @property
    def senses(self) -> list[Sense]:
        """Get all senses as a list."""
        if self.Sense is None:
            return []
        if isinstance(self.Sense, list):
            return self.Sense
        return [self.Sense]

    @property
    def related_forms(self) -> list[RelatedForm]:
        """Get all related forms as a list."""
        if self.RelatedForm is None:
            return []
        if isinstance(self.RelatedForm, list):
            return self.RelatedForm
        return [self.RelatedForm]


class Lexicon(BaseModel):
    """
    The lexicon containing all lexical entries.
    """

    LexicalEntry: list[LexicalEntry] = Field(
        default_factory=list, description="List of dictionary entries"
    )


class GlobalInformation(BaseModel):
    """
    Global metadata about the dictionary.
    Contains label, creation date, and language coding information.
    """

    feat: list[Feat] = Field(
        default_factory=list, description="Global information features"
    )

    @property
    def label(self) -> Optional[str]:
        """Get the dictionary label."""
        for f in self.feat:
            if f.att == "label":
                return f.val
        return None

    @property
    def creation_date(self) -> Optional[str]:
        """Get the creation date."""
        for f in self.feat:
            if f.att == "creationDate":
                return f.val
        return None

    @property
    def language_coding(self) -> Optional[str]:
        """Get the language coding standard used."""
        for f in self.feat:
            if f.att == "languageCoding":
                return f.val
        return None


class LexicalResource(BaseModel):
    """
    Root model representing the entire Korean dictionary resource.
    Contains global information and the lexicon with all entries.
    """

    GlobalInformation: GlobalInformation = Field(..., description="Dictionary metadata")
    Lexicon: Lexicon = Field(..., description="The lexicon containing all entries")

    @property
    def entries(self) -> list[LexicalEntry]:
        """Get all lexical entries."""
        return self.Lexicon.LexicalEntry

    def get_entry_by_id(self, entry_id: str) -> Optional[LexicalEntry]:
        """
        Find an entry by its ID.

        Args:
            entry_id: The entry ID to search for.

        Returns:
            The matching LexicalEntry or None if not found.
        """
        for entry in self.entries:
            if entry.entry_id == entry_id:
                return entry
        return None

    def search_by_word(self, word: str) -> list[LexicalEntry]:
        """
        Search for entries by written form.

        Args:
            word: The word to search for (exact match).

        Returns:
            List of matching entries (may include homonyms).
        """
        return [entry for entry in self.entries if entry.written_form == word]

    def search_by_part_of_speech(self, pos: str) -> list[LexicalEntry]:
        """
        Search for entries by part of speech.

        Args:
            pos: Part of speech in Korean (e.g., '명사', '동사', '형용사').

        Returns:
            List of matching entries.
        """
        return [entry for entry in self.entries if entry.part_of_speech == pos]


class KoreanDictionary(BaseModel):
    """
    Top-level wrapper for the JSON file structure.
    The JSON file has 'LexicalResource' as the root key.
    """

    LexicalResource: LexicalResource = Field(..., description="The lexical resource")

    @classmethod
    def from_file(cls, filepath: str) -> "KoreanDictionary":
        """
        Load a Korean dictionary from a JSON file.

        Args:
            filepath: Path to the JSON file.

        Returns:
            A KoreanDictionary instance.

        Example:
            >>> dictionary = KoreanDictionary.from_file('1_5000_20260319.json')
            >>> entries = dictionary.LexicalResource.entries
            >>> print(f"Loaded {len(entries)} entries")
        """
        import json

        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        return cls.model_validate(data)


# Convenience type aliases
DictionaryEntry = LexicalEntry
WordSense = Sense
Translation = Equivalent
