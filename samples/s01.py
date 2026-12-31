def moving_average(values, size):
    """Return the mean of every full window of `size` consecutive values."""
    if size <= 0:
        raise ValueError("size must be positive")
    if len(values) < size:
        return []

    averages = []
    for start in range(len(values) - size):
        window = values[start:start + size]
        averages.append(sum(window) / size)
    return averages
