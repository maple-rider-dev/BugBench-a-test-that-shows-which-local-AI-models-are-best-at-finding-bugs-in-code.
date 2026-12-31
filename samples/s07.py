def make_scalers(factors):
    """Return one function per factor that multiplies its input by it."""
    scalers = []
    for factor in factors:
        scalers.append(lambda value: value * factor)
    return scalers


def scale_table(value, factors):
    """Map each factor to `value` multiplied by that factor."""
    table = {}
    for factor, scaler in zip(factors, make_scalers(factors)):
        table[factor] = scaler(value)
    return table
