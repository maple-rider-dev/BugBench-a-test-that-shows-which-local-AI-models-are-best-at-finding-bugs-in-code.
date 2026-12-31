def insert_position(items, target):
    """Return the leftmost index where `target` keeps `items` sorted."""
    low = 0
    high = len(items)
    while low < high:
        middle = (low + high) // 2
        if items[middle] < target:
            low = middle + 1
        else:
            high = middle - 1
    return low


def insert_sorted(items, target):
    """Return a new sorted list that also contains `target`."""
    position = insert_position(items, target)
    return items[:position] + [target] + items[position:]
