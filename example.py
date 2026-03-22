"""
Example usage of the Korean Dictionary Models.

This script demonstrates how to load and work with the Korean dictionary data.
"""

from korean_dict_models import KoreanDictionary


def main():
    # Load the dictionary from JSON file
    print("Loading dictionary...")
    dictionary = KoreanDictionary.from_file("1_5000_20260319.json")

    # Access global information
    global_info = dictionary.LexicalResource.GlobalInformation
    print(f"\nDictionary: {global_info.label}")
    print(f"Created: {global_info.creation_date}")
    print(f"Language coding: {global_info.language_coding}")

    # Get all entries
    entries = dictionary.LexicalResource.entries
    print(f"\nTotal entries: {len(entries)}")

    # Example: Search for a specific word
    print("\n--- Searching for '가' ---")
    results = dictionary.LexicalResource.search_by_word("가")
    for entry in results:
        print(f"\nEntry ID: {entry.entry_id}")
        print(f"Word: {entry.written_form}")
        print(f"Part of Speech: {entry.part_of_speech}")
        print(f"Level: {entry.vocabulary_level}")
        print(f"Homonym #: {entry.homonym_number}")

        # Get pronunciation if available
        if entry.WordForm:
            print(f"Pronunciation: {entry.WordForm.pronunciation}")
            print(f"Audio: {entry.WordForm.sound_url}")

        # Print senses
        for i, sense in enumerate(entry.senses, 1):
            print(f"\n  Sense {i}: {sense.definition}")

            # Get English translation
            english = sense.get_equivalent("영어")
            if english:
                print(f"    English: {english.get('lemma')}")
                print(f"    Definition: {english.get('definition')}")

    # Example: Find entries by part of speech
    print("\n\n--- Nouns (first 5) ---")
    nouns = dictionary.LexicalResource.search_by_part_of_speech("명사")[:5]
    for entry in nouns:
        print(
            f"  {entry.written_form}: {entry.senses[0].definition if entry.senses else 'N/A'}"
        )

    # Example: Get entry by ID
    print("\n\n--- Get entry by ID ---")
    entry = dictionary.LexicalResource.get_entry_by_id("27733")
    if entry:
        print(f"Entry 27733: {entry.written_form}")
        print(f"Category: {entry.semantic_category}")

    # Example: Access related forms
    print("\n\n--- Entries with related forms ---")
    for entry in entries[:20]:
        if entry.related_forms:
            print(f"\n{entry.written_form}:")
            for related in entry.related_forms:
                print(
                    f"  - {related.relation_type}: {related.written_form} (ID: {related.related_id})"
                )


if __name__ == "__main__":
    main()
