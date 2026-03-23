"""
Example: Filter LexicalEntry by lexicalUnit, partOfSpeech, and writtenForm length.

This script demonstrates how to filter dictionary entries by:
- lexicalUnit: "단어" (word)
- partOfSpeech: "명사" (noun)
- writtenForm length: >= 2 characters

Also shows SenseExample where type is "문장" (sentence) or "대화" (dialogue).
"""

from korean_dict_models import KoreanDictionary, LexicalEntry


def print_sense_examples(entry: LexicalEntry) -> None:
    """Print sentence and dialogue examples for an entry."""
    for sense in entry.senses:
        for example in sense.sense_examples:
            # Filter by type: "문장" (sentence) or "대화" (dialogue)
            if example.example_type in ("문장", "대화"):
                example_texts = example.examples
                if example_texts:
                    print(f"      [{example.example_type}] {example_texts[0]}")
                    # For dialogues, there may be multiple lines
                    for text in example_texts[1:]:
                        print(f"                {text}")


def main() -> None:
    # Load the dictionary
    print("Loading dictionary...")
    dictionary = KoreanDictionary.from_xml_file("1_5000_20260319.xml")
    print(f"Total entries: {len(dictionary.entries)}\n")

    # Filter entries by:
    # - lexicalUnit="단어"
    # - partOfSpeech="명사"
    # - writtenForm length >= 2
    min_length = 2
    filtered_entries = [
        entry
        for entry in dictionary.entries
        if entry.lexical_unit == "단어"
        and entry.part_of_speech == "명사"
        and entry.written_form is not None
        and len(entry.written_form) >= min_length
    ]

    print(
        f"Filtered entries (lexicalUnit='단어', partOfSpeech='명사', len(writtenForm)>={min_length}): {len(filtered_entries)}\n"
    )

    # Display first 20 entries with sentence/dialogue examples
    print("--- First 20 entries with 문장/대화 examples ---")
    count = 0
    for entry in filtered_entries:
        # Check if entry has any 문장 or 대화 examples
        has_examples = False
        for sense in entry.senses:
            for example in sense.sense_examples:
                if example.example_type in ("문장", "대화"):
                    has_examples = True
                    break
            if has_examples:
                break

        if not has_examples:
            continue

        # Get first definition if available
        definition = None
        if entry.senses:
            definition = entry.senses[0].definition
        if definition and len(definition) > 60:
            definition = definition[:60] + "..."

        print(f"  {entry.entry_id}: {entry.written_form}")
        print(f"      Definition: {definition}")
        print_sense_examples(entry)
        print()

        count += 1
        if count >= 20:
            break

    # Also show statistics
    print("\n--- Statistics ---")
    entries_with_sentence = sum(
        1
        for entry in filtered_entries
        if any(ex.example_type == "문장" for sense in entry.senses for ex in sense.sense_examples)
    )
    entries_with_dialogue = sum(
        1
        for entry in filtered_entries
        if any(ex.example_type == "대화" for sense in entry.senses for ex in sense.sense_examples)
    )
    print(f"Entries with 문장 (sentence) examples: {entries_with_sentence}")
    print(f"Entries with 대화 (dialogue) examples: {entries_with_dialogue}")


if __name__ == "__main__":
    main()
