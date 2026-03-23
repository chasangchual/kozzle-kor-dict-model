"""
Korean Dictionary Models

Pydantic-XML models for representing the Korean Basic Dictionary (한국어기초사전) XML structure.
These models can be used to parse and validate the dictionary data from the National Institute
of Korean Language (국립국어원).

Usage:
    from korean_dict_models import KoreanDictionary

    # Load from XML file
    dictionary = KoreanDictionary.from_xml_file('1_5000_20260319.xml')

    # Access entries
    for entry in dictionary.entries:
        print(f"{entry.written_form}: {entry.part_of_speech}")
"""

from __future__ import annotations
import re
from typing import Iterator, Optional
from pydantic_xml import BaseXmlModel, attr, element


# Pattern to match invalid XML 1.0 characters (control chars except tab, newline, carriage return)
_INVALID_XML_CHARS_PATTERN = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x84\x86-\x9f]")


def sanitize_xml(content: str) -> str:
    """
    Remove invalid XML 1.0 characters from content.

    XML 1.0 does not allow certain control characters (0x00-0x08, 0x0B, 0x0C, 0x0E-0x1F).
    This function removes them to allow parsing of malformed XML data.

    Args:
        content: XML content as string.

    Returns:
        Sanitized XML content with invalid characters removed.

    Example:
        >>> with open('file.xml', encoding='utf-8') as f:
        ...     content = f.read()
        >>> clean_content = sanitize_xml(content)
    """
    return _INVALID_XML_CHARS_PATTERN.sub("", content)


def sanitize_xml_file(input_path: str, output_path: Optional[str] = None) -> str:
    """
    Sanitize an XML file by removing invalid XML 1.0 characters.

    Args:
        input_path: Path to the input XML file.
        output_path: Path to write the sanitized XML file.
                    If None, overwrites the input file.

    Returns:
        Path to the sanitized file.

    Example:
        >>> # Overwrite the original file
        >>> sanitize_xml_file('1_5000_20260319.xml')
        >>> # Or write to a new file
        >>> sanitize_xml_file('1_5000_20260319.xml', '1_5000_20260319_clean.xml')
    """
    with open(input_path, encoding="utf-8") as f:
        content = f.read()

    sanitized = sanitize_xml(content)

    target_path = output_path if output_path else input_path
    with open(target_path, "w", encoding="utf-8") as f:
        f.write(sanitized)

    return target_path


class Feat(BaseXmlModel, tag="feat"):
    """
    Feature attribute-value pair.
    Used throughout the dictionary to represent various properties.

    XML: <feat att="..." val="..." />
    """

    att: str = attr(name="att")
    val: Optional[str] = attr(name="val", default=None)


class Multimedia(BaseXmlModel, tag="Multimedia"):
    """
    Multimedia content (images, etc.) associated with a sense.

    XML: <Multimedia><feat att="type" val="사진"/>...</Multimedia>
    """

    feat: list[Feat] = element(tag="feat", default=[])

    @property
    def media_type(self) -> Optional[str]:
        """Get the media type (e.g., 사진/photo)."""
        for f in self.feat:
            if f.att == "type":
                return f.val
        return None

    @property
    def label(self) -> Optional[str]:
        """Get the media label."""
        for f in self.feat:
            if f.att == "label":
                return f.val
        return None

    @property
    def url(self) -> Optional[str]:
        """Get the media URL."""
        for f in self.feat:
            if f.att == "url":
                return f.val
        return None


class Equivalent(BaseXmlModel, tag="Equivalent"):
    """
    Translation equivalent in another language.
    Contains language, lemma (translated word), and definition in that language.

    XML: <Equivalent><feat att="language" val="영어"/>...</Equivalent>
    """

    feat: list[Feat] = element(tag="feat", default=[])

    @property
    def language(self) -> Optional[str]:
        """Get the language name."""
        for f in self.feat:
            if f.att == "language":
                return f.val
        return None

    @property
    def lemma(self) -> Optional[str]:
        """Get the translated word/lemma."""
        for f in self.feat:
            if f.att == "lemma":
                return f.val
        return None

    @property
    def definition(self) -> Optional[str]:
        """Get the definition in that language."""
        for f in self.feat:
            if f.att == "definition":
                return f.val
        return None


class SenseExample(BaseXmlModel, tag="SenseExample"):
    """
    Example usage of a word sense.
    Contains type (구/phrase, 문장/sentence, 대화/dialogue) and example text.

    XML: <SenseExample><feat att="type" val="구"/><feat att="example" val="..."/></SenseExample>
    """

    feat: list[Feat] = element(tag="feat", default=[])

    @property
    def example_type(self) -> Optional[str]:
        """Get the example type (구/phrase, 문장/sentence, 대화/dialogue)."""
        for f in self.feat:
            if f.att == "type":
                return f.val
        return None

    @property
    def examples(self) -> list[str]:
        """Get all example texts (may have multiple for dialogues)."""
        return [f.val for f in self.feat if f.att == "example" and f.val is not None]

    @property
    def example(self) -> Optional[str]:
        """Get the first example text."""
        examples = self.examples
        return examples[0] if examples else None


class SenseRelation(BaseXmlModel, tag="SenseRelation"):
    """
    Relation to another sense (e.g., antonym, synonym).

    XML: <SenseRelation><feat att="type" val="반대말"/>...</SenseRelation>
    """

    feat: list[Feat] = element(tag="feat", default=[])

    @property
    def relation_type(self) -> Optional[str]:
        """Get the relation type (e.g., 반대말/antonym)."""
        for f in self.feat:
            if f.att == "type":
                return f.val
        return None

    @property
    def related_id(self) -> Optional[str]:
        """Get the ID of the related entry."""
        for f in self.feat:
            if f.att == "id":
                return f.val
        return None

    @property
    def related_lemma(self) -> Optional[str]:
        """Get the lemma of the related word."""
        for f in self.feat:
            if f.att == "lemma":
                return f.val
        return None

    @property
    def homonym_number(self) -> Optional[str]:
        """Get the homonym number of the related word."""
        for f in self.feat:
            if f.att == "homonymNumber":
                return f.val
        return None


class Sense(BaseXmlModel, tag="Sense"):
    """
    A specific meaning/sense of a lexical entry.
    Contains definition, equivalents in other languages, and usage examples.

    XML: <Sense att="id" val="1"><feat att="definition" val="..."/>...</Sense>
    """

    att: Optional[str] = attr(name="att", default=None)
    val: Optional[str] = attr(name="val", default=None)
    feat: list[Feat] = element(tag="feat", default=[])
    multimedia: list[Multimedia] = element(tag="Multimedia", default=[])
    sense_examples: list[SenseExample] = element(tag="SenseExample", default=[])
    equivalents: list[Equivalent] = element(tag="Equivalent", default=[])
    sense_relations: list[SenseRelation] = element(tag="SenseRelation", default=[])

    @property
    def sense_id(self) -> Optional[str]:
        """Get the sense ID."""
        return self.val

    @property
    def definition(self) -> Optional[str]:
        """Extract the Korean definition from feat."""
        for f in self.feat:
            if f.att == "definition":
                return f.val
        return None

    @property
    def annotation(self) -> Optional[str]:
        """Extract annotation from feat if available."""
        for f in self.feat:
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
        for equiv in self.equivalents:
            if equiv.language == language:
                result = {}
                if equiv.lemma:
                    result["lemma"] = equiv.lemma
                if equiv.definition:
                    result["definition"] = equiv.definition
                return result if result else None
        return None

    def get_antonym(self) -> Optional[SenseRelation]:
        """Get the antonym relation if available."""
        for rel in self.sense_relations:
            if rel.relation_type == "반대말":
                return rel
        return None

    def get_synonym(self) -> Optional[SenseRelation]:
        """Get the synonym relation if available."""
        for rel in self.sense_relations:
            if rel.relation_type == "비슷한말":
                return rel
        return None


class FormRepresentation(BaseXmlModel, tag="FormRepresentation"):
    """
    Alternative form representation (e.g., abbreviated forms).

    XML: <FormRepresentation><feat att="type" val="준말"/>...</FormRepresentation>
    """

    feat: list[Feat] = element(tag="feat", default=[])

    @property
    def form_type(self) -> Optional[str]:
        """Get the form type (e.g., 준말/abbreviation)."""
        for f in self.feat:
            if f.att == "type":
                return f.val
        return None

    @property
    def written_form(self) -> Optional[str]:
        """Get the written form."""
        for f in self.feat:
            if f.att == "writtenForm":
                return f.val
        return None

    @property
    def pronunciation(self) -> Optional[str]:
        """Get the pronunciation."""
        for f in self.feat:
            if f.att == "pronunciation":
                return f.val
        return None


class WordForm(BaseXmlModel, tag="WordForm"):
    """
    Pronunciation, conjugation, and form information for a word.
    Contains pronunciation type, phonetic representation, audio URL, and form representations.

    XML: <WordForm><feat att="type" val="발음"/>...</WordForm>
    """

    feat: list[Feat] = element(tag="feat", default=[])
    form_representations: list[FormRepresentation] = element(tag="FormRepresentation", default=[])

    @property
    def form_type(self) -> Optional[str]:
        """Get the form type (발음/pronunciation, 활용/conjugation)."""
        for f in self.feat:
            if f.att == "type":
                return f.val
        return None

    @property
    def written_form(self) -> Optional[str]:
        """Get the written form."""
        for f in self.feat:
            if f.att == "writtenForm":
                return f.val
        return None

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


class Lemma(BaseXmlModel, tag="Lemma"):
    """
    The headword/lemma of a lexical entry.
    Contains the written form of the word.

    XML: <Lemma><feat att="writtenForm" val="가"/></Lemma>
    """

    feat: list[Feat] = element(tag="feat", default=[])

    @property
    def written_form(self) -> Optional[str]:
        """Extract the written form of the lemma."""
        for f in self.feat:
            if f.att == "writtenForm":
                return f.val
        return None


class RelatedForm(BaseXmlModel, tag="RelatedForm"):
    """
    Related word forms (e.g., derived words, compound words).
    Contains relationship type, ID, and written form.

    XML: <RelatedForm><feat att="type" val="파생어"/>...</RelatedForm>
    """

    feat: list[Feat] = element(tag="feat", default=[])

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


class LexicalEntry(BaseXmlModel, tag="LexicalEntry", search_mode="unordered"):
    """
    A dictionary entry representing a word or morpheme.
    Contains the lemma, senses, word forms, and metadata.

    XML: <LexicalEntry att="id" val="27733">...</LexicalEntry>

    Note: search_mode="unordered" is required because feat elements are interleaved
    with other child elements in the source XML.
    """

    att: Optional[str] = attr(name="att", default=None)
    val: Optional[str] = attr(name="val", default=None)
    feat: list[Feat] = element(tag="feat", default=[])
    lemma: Lemma = element(tag="Lemma")
    word_forms: list[WordForm] = element(tag="WordForm", default=[])
    related_forms: list[RelatedForm] = element(tag="RelatedForm", default=[])
    senses: list[Sense] = element(tag="Sense", default=[])

    @property
    def entry_id(self) -> Optional[str]:
        """Get the entry ID."""
        return self.val

    @property
    def written_form(self) -> Optional[str]:
        """Get the written form of the word."""
        return self.lemma.written_form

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
    def subject_category(self) -> Optional[str]:
        """Get the subject category."""
        for f in self.feat:
            if f.att == "subjectCategiory":  # Note: typo in original XML
                return f.val
        return None

    @property
    def annotation(self) -> Optional[str]:
        """Get the annotation/usage note."""
        for f in self.feat:
            if f.att == "annotation":
                return f.val
        return None

    @property
    def pronunciation(self) -> Optional[str]:
        """Get the primary pronunciation."""
        for wf in self.word_forms:
            if wf.form_type == "발음" and wf.pronunciation:
                return wf.pronunciation
        return None

    @property
    def sound_url(self) -> Optional[str]:
        """Get the primary audio URL."""
        for wf in self.word_forms:
            if wf.form_type == "발음" and wf.sound_url:
                return wf.sound_url
        return None

    def get_conjugations(self) -> list[WordForm]:
        """Get all conjugation forms."""
        return [wf for wf in self.word_forms if wf.form_type == "활용"]


class Lexicon(BaseXmlModel, tag="Lexicon"):
    """
    The lexicon containing all lexical entries.

    XML: <Lexicon><feat att="language" val="kor"/>...</Lexicon>
    """

    feat: list[Feat] = element(tag="feat", default=[])
    lexical_entries: list[LexicalEntry] = element(tag="LexicalEntry", default=[])

    @property
    def language(self) -> Optional[str]:
        """Get the lexicon language code."""
        for f in self.feat:
            if f.att == "language":
                return f.val
        return None


class GlobalInformation(BaseXmlModel, tag="GlobalInformation"):
    """
    Global metadata about the dictionary.
    Contains label, creation date, and language coding information.

    XML: <GlobalInformation><feat att="label" val="..."/>...</GlobalInformation>
    """

    feat: list[Feat] = element(tag="feat", default=[])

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


class LexicalResource(BaseXmlModel, tag="LexicalResource"):
    """
    Root model representing the entire Korean dictionary resource.
    Contains global information and the lexicon with all entries.

    XML: <LexicalResource dtdVersion="16">...</LexicalResource>
    """

    dtd_version: Optional[str] = attr(name="dtdVersion", default=None)
    global_information: GlobalInformation = element(tag="GlobalInformation")
    lexicon: Lexicon = element(tag="Lexicon")

    @property
    def entries(self) -> list[LexicalEntry]:
        """Get all lexical entries."""
        return self.lexicon.lexical_entries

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

    def search_by_level(self, level: str) -> list[LexicalEntry]:
        """
        Search for entries by vocabulary level.

        Args:
            level: Vocabulary level in Korean (초급, 중급, 고급).

        Returns:
            List of matching entries.
        """
        return [entry for entry in self.entries if entry.vocabulary_level == level]


class KoreanDictionary(BaseXmlModel, tag="LexicalResource"):
    """
    Top-level wrapper matching the root XML element.
    Alias for LexicalResource with additional convenience methods.

    XML: <LexicalResource dtdVersion="16">...</LexicalResource>
    """

    dtd_version: Optional[str] = attr(name="dtdVersion", default=None)
    global_information: GlobalInformation = element(tag="GlobalInformation")
    lexicon: Lexicon = element(tag="Lexicon")

    @classmethod
    def from_xml_file(cls, filepath: str) -> "KoreanDictionary":
        """
        Load a Korean dictionary from an XML file.

        Args:
            filepath: Path to the XML file.

        Returns:
            A KoreanDictionary instance.

        Note:
            Invalid XML characters (control characters) are automatically removed
            from the input to handle malformed source data.

        Example:
            >>> dictionary = KoreanDictionary.from_xml_file('1_5000_20260319.xml')
            >>> print(f"Loaded {len(dictionary.entries)} entries")
        """
        with open(filepath, encoding="utf-8") as f:
            content = f.read()
        sanitized = sanitize_xml(content)
        return cls.from_xml(sanitized.encode("utf-8"))

    @classmethod
    def from_xml_string(cls, xml_string: str) -> "KoreanDictionary":
        """
        Load a Korean dictionary from an XML string.

        Args:
            xml_string: XML content as string.

        Returns:
            A KoreanDictionary instance.
        """
        return cls.from_xml(xml_string.encode("utf-8"))

    @property
    def entries(self) -> list[LexicalEntry]:
        """Get all lexical entries."""
        return self.lexicon.lexical_entries

    @property
    def label(self) -> Optional[str]:
        """Get the dictionary label."""
        return self.global_information.label

    @property
    def creation_date(self) -> Optional[str]:
        """Get the creation date."""
        return self.global_information.creation_date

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

    def search_by_level(self, level: str) -> list[LexicalEntry]:
        """
        Search for entries by vocabulary level.

        Args:
            level: Vocabulary level in Korean (초급, 중급, 고급).

        Returns:
            List of matching entries.
        """
        return [entry for entry in self.entries if entry.vocabulary_level == level]

    def __len__(self) -> int:
        """Return the number of entries in the dictionary."""
        return len(self.entries)

    def __iter__(self) -> Iterator[LexicalEntry]:
        """Iterate over all entries."""
        return iter(self.entries)


# Convenience type aliases
DictionaryEntry = LexicalEntry
WordSense = Sense
Translation = Equivalent
