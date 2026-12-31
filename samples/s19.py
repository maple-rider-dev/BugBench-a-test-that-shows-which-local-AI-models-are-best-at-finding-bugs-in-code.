def word_lengths(words):
    """Return the length of each word."""
    return [len(word) for word in words]


def count_long_words(text, minimum):
    """Count the words in `text` with at least `minimum` letters."""
    total = 0
    for length in word_lengths(text.split()):
        if length >= minimum:
            total += 1
        return total
    return 0
