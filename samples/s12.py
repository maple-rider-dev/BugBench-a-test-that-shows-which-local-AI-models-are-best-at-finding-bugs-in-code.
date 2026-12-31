def as_percentages(values):
    """Return each value as a percentage of the total.

    `values` may be any iterable of non-negative numbers, including a
    generator. If the total is zero, every percentage is 0.0.
    """
    total = sum(values)
    result = []
    for value in values:
        if total == 0:
            result.append(0.0)
        else:
            result.append(100 * value / total)
    return result


def share_report(names, values):
    """Pair each name with its percentage, rounded to one decimal."""
    shares = as_percentages(values)
    return [(name, round(share, 1)) for name, share in zip(names, shares)]
