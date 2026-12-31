def split_bill(total_cents, people):
    """Split an amount into whole cents that add up to the total.

    The shares differ by at most one cent, with larger shares first.
    """
    if people <= 0:
        raise ValueError("people must be positive")
    base, extra = divmod(total_cents, people)
    shares = []
    for index in range(people):
        if index <= extra:
            shares.append(base + 1)
        else:
            shares.append(base)
    return shares


def format_shares(shares):
    """Format non-negative cent amounts as strings such as '3.05'."""
    return [f"{share // 100}.{share % 100:02d}" for share in shares]
