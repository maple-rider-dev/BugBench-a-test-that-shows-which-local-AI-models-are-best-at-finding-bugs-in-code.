def merge_intervals(intervals):
    """Merge overlapping or touching (start, end) pairs.

    Every pair has start <= end. The result is sorted by start.
    """
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = end
        else:
            merged.append([start, end])
    return [tuple(pair) for pair in merged]


def total_covered(intervals):
    """Return the total length covered by the intervals."""
    return sum(end - start for start, end in merge_intervals(intervals))
