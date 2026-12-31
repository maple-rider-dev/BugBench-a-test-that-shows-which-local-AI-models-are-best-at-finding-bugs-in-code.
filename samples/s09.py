def find_first(items, target):
    """Return the index of the first `target` in sorted `items`, or -1."""
    low = 0
    high = len(items)
    while low < high:
        middle = (low + high) // 2
        if items[middle] < target:
            low = middle + 1
        else:
            high = middle
    if low < len(items) and items[low] == target:
        return low
    return -1


def contains(items, target):
    """Return True if sorted `items` contains `target`."""
    return find_first(items, target) != -1
