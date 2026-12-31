def subsets_with_sum(numbers, target):
    """Return every subset of the positive `numbers` that adds up to `target`.

    Numbers are taken in order, and each one is used at most once.
    """
    results = []
    chosen = []

    def search(index, remaining):
        if remaining == 0:
            results.append(chosen)
            return
        for i in range(index, len(numbers)):
            if numbers[i] <= remaining:
                chosen.append(numbers[i])
                search(i + 1, remaining - numbers[i])
                chosen.pop()

    search(0, target)
    return results
