
import os
import pickle
import urllib.request
from bisect import insort

# ==========================================
# CONFIGURATION
# ==========================================

DICTIONARY_URL = (
    "https://raw.githubusercontent.com/"
    "dwyl/english-words/master/words_alpha.txt"
)

DICTIONARY_FILE = "words.txt"
CACHE_FILE = "word_index.pkl"

CACHE_VERSION = 1
RESULT_LIMIT = 20


# ==========================================
# DICTIONARY
# ==========================================

def download_dictionary():
    if os.path.exists(DICTIONARY_FILE):
        return

    print("[INIT] Downloading English dictionary...")

    urllib.request.urlretrieve(
        DICTIONARY_URL,
        DICTIONARY_FILE
    )

    print("[INIT] Dictionary downloaded.")


# ==========================================
# INDEX BUILDER
# ==========================================

def insert_top(collection, item):
    """Keep only the 20 best sorted entries."""

    if len(collection) < RESULT_LIMIT:
        insort(collection, item)

    elif item < collection[-1]:
        insort(collection, item)
        collection.pop()


def build_index():
    download_dictionary()

    print("[INIT] Building trigram index...")

    # Each entry:
    # [total_count, shortest_words, longest_words]

    index = {}
    seen = set()

    with open(DICTIONARY_FILE, "r", encoding="utf-8") as file:

        for line in file:
            word = line.strip().lower()

            if not word.isascii() or not word.isalpha():
                continue

            if len(word) < 3 or word in seen:
                continue

            seen.add(word)

            # Get unique 3-letter sequences
            sequences = {
                word[i:i+3]
                for i in range(len(word) - 2)
            }

            for sequence in sequences:

                if sequence not in index:
                    index[sequence] = [0, [], []]

                entry = index[sequence]

                entry[0] += 1

                # Shortest: ascending length
                insert_top(
                    entry[1],
                    (len(word), word)
                )

                # Longest: descending length
                insert_top(
                    entry[2],
                    (-len(word), word)
                )

    # Remove sorting keys before storing
    final_index = {}

    for sequence, entry in index.items():

        count, shortest, longest = entry

        final_index[sequence] = (
            count,
            [word for length, word in shortest],
            [word for length, word in longest]
        )

    print(f"[INIT] Indexed {len(final_index):,} sequences.")
    print(f"[INIT] Processed {len(seen):,} unique words.")

    return final_index


# ==========================================
# CACHE SYSTEM
# ==========================================

def load_index():

    if os.path.exists(CACHE_FILE):

        try:
            print("[INIT] Loading cached index...")

            with open(CACHE_FILE, "rb") as file:
                cache = pickle.load(file)

            if cache["version"] == CACHE_VERSION:
                print("[INIT] Cache loaded successfully.")
                return cache["index"]

        except Exception:
            print("[INIT] Cache invalid. Rebuilding...")

    index = build_index()

    print("[INIT] Saving index...")

    with open(CACHE_FILE, "wb") as file:
        pickle.dump(
            {
                "version": CACHE_VERSION,
                "index": index
            },
            file,
            protocol=pickle.HIGHEST_PROTOCOL
        )

    print("[INIT] Cache saved.")

    return index


# ==========================================
# SEARCH ENGINE
# ==========================================

INDEX = load_index()


def f(query):

    query = query.lower().strip()

    if len(query) != 3 or not query.isascii() or not query.isalpha():
        print("[ERROR] Input must contain exactly 3 English letters.")
        return

    result = INDEX.get(query)

    if result is None:
        print(f"\nNo matches found for '{query}'.")
        return

    count, shortest, longest = result

    print("\n" + "=" * 55)
    print(f" SEARCH: {query.upper()}")
    print(f" TOTAL MATCHES: {count:,}")
    print("=" * 55)

    print("\n[20 SHORTEST WORDS]")

    for i, word in enumerate(shortest, 1):
        print(f"{i:2}. {word:<35} {len(word):>3} letters")

    print("\n[20 LONGEST WORDS]")

    for i, word in enumerate(longest, 1):
        print(f"{i:2}. {word:<35} {len(word):>3} letters")

    print("\n" + "=" * 55)


# ==========================================
# TERMINAL INTERFACE
# ==========================================

def main():

    print("\n" + "=" * 55)
    print("          TRIGRAM WORD FINDER")
    print("=" * 55)

    print("Commands:")
    print("  >>abc    Search for a 3-letter sequence")
    print("  >>help   Show commands")
    print("  >>exit   Exit the program")

    print("=" * 55)

    while True:

        try:
            command = input("\n$ ").strip()

        except (KeyboardInterrupt, EOFError):
            print("\n[EXIT] Goodbye.")
            break

        if not command:
            continue

        if not command.startswith(">>"):
            print("[ERROR] Commands must start with >>")
            continue

        query = command[2:].strip().lower()

        if query == "exit":
            print("[EXIT] Goodbye.")
            break

        elif query == "help":
            print("\n>>abc  - Search for a sequence")
            print(">>help - Show commands")
            print(">>exit - Exit the program")

        else:
            f(query)


# ==========================================
# START
# ==========================================

if __name__ == "__main__":
    main()
