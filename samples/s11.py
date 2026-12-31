def chunk(items, size):
    """Split a list into lists of `size` items; the last may be shorter."""
    if size <= 0:
        raise ValueError("size must be positive")
    return [items[i:i + size] for i in range(0, len(items), size)]


def page(items, number, size):
    """Return page `number`, counting from 1, or [] past the end."""
    if number < 1:
        raise ValueError("number must be at least 1")
    pages = chunk(items, size)
    if number > len(pages):
        return []
    return pages[number - 1]
