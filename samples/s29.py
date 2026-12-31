def flatten(value):
    """Yield the items of nested lists and tuples from left to right."""
    if isinstance(value, (list, tuple)):
        for item in value:
            yield from flatten(item)
    else:
        yield value


def unique(values):
    """Return the hashable values without repeats, in first-seen order."""
    seen = set()
    result = []
    for value in values:
        if value not in seen:
            seen.add(value)
            result.append(value)
    return result


def unique_nested(value):
    """Return the distinct items of a nested list in first-seen order."""
    return unique(flatten(value))
