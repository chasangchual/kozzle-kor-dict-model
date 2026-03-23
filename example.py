"""
Example usage of the Korean Dictionary Models.

This script demonstrates how to load and work with the Korean dictionary XML data.
"""

from korean_dict_models import KoreanDictionary


def main():
    # Load the dictionary from XML file
    print("Loading dictionary...")
    dictionary = KoreanDictionary.from_xml_file("1_5000_20260319.xml")

    # Access global information
    print(f"\nDictionary: {dictionary.label}")
    print(f"Created: {dictionary.creation_date}")
    print(f"DTD Version: {dictionary.dtd_version}")
    print(f"Language: {dictionary.lexicon.language}")

    # Get all entries
    print(f"\nTotal entries: {len(dictionary)}")

    # Example: Search for a specific word
    print("\n--- Searching for '가' ---")
    results = dictionary.search_by_word("가")
    for entry in results:
        print(f"\nEntry ID: {entry.entry_id}")
        print(f"Word: {entry.written_form}")
        print(f"Part of Speech: {entry.part_of_speech}")
        print(f"Level: {entry.vocabulary_level}")
        print(f"Homonym #: {entry.homonym_number}")
        print(f"Origin: {entry.origin}")

        # Get pronunciation if available
        if entry.pronunciation:
            print(f"Pronunciation: {entry.pronunciation}")
        if entry.sound_url:
            print(f"Audio: {entry.sound_url}")

        # Print senses
        for i, sense in enumerate(entry.senses, 1):
            print(f"\n  Sense {i}: {sense.definition}")
            if sense.annotation:
                print(f"    Note: {sense.annotation}")

            # Get English translation
            english = sense.get_equivalent("영어")
            if english:
                print(f"    English: {english.get('lemma')}")
                print(f"    Definition: {english.get('definition')}")

            # Check for antonyms
            antonym = sense.get_antonym()
            if antonym:
                print(
                    f"    Antonym: {antonym.related_lemma} (ID: {antonym.related_id})"
                )

            # Show examples
            for ex in sense.sense_examples[:2]:  # Show first 2 examples
                print(f"    Example ({ex.example_type}): {ex.example}")

            # Show multimedia if available
            for mm in sense.multimedia:
                print(f"    Image: {mm.label} - {mm.url}")

    # Example: Find entries by part of speech
    print("\n\n--- Nouns (first 5) ---")
    nouns = dictionary.search_by_part_of_speech("명사")[:5]
    for entry in nouns:
        definition = entry.senses[0].definition if entry.senses else "N/A"
        print(f"  {entry.written_form}: {definition}")

    # Example: Find entries by vocabulary level
    print("\n\n--- Beginner level words (first 5) ---")
    beginner = dictionary.search_by_level("초급")[:5]
    for entry in beginner:
        print(f"  {entry.written_form} ({entry.part_of_speech})")

    # Example: Get entry by ID
    print("\n\n--- Get entry by ID ---")
    entry = dictionary.get_entry_by_id("27733")
    if entry:
        print(f"Entry 27733: {entry.written_form}")
        print(f"Category: {entry.semantic_category}")

    # Example: Access related forms
    print("\n\n--- Entries with related forms ---")
    for entry in dictionary.entries[:50]:
        if entry.related_forms:
            print(f"\n{entry.written_form}:")
            for related in entry.related_forms:
                print(
                    f"  - {related.relation_type}: {related.written_form} (ID: {related.related_id})"
                )

    # Example: Access conjugations
    print("\n\n--- Entries with conjugations ---")
    count = 0
    for entry in dictionary.entries:
        conjugations = entry.get_conjugations()
        if conjugations and count < 3:
            print(f"\n{entry.written_form} conjugations:")
            for conj in conjugations[:3]:  # Show first 3 conjugations
                abbrev = ""
                if conj.form_representations:
                    abbrev = f" (abbrev: {conj.form_representations[0].written_form})"
                print(f"  - {conj.written_form}{abbrev}")
            count += 1

    # Example: Iterate over dictionary
    print("\n\n--- First 3 entries (using iteration) ---")
    for i, entry in enumerate(dictionary):
        if i >= 3:
            break
        print(f"  {entry.written_form}: {entry.part_of_speech}")


if __name__ == "__main__":
    main()
