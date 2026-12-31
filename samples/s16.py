class Account:
    def __init__(self, name, role):
        self.name = name
        self.role = role


def with_role(accounts, role):
    """Return the names of accounts whose role has the same text as `role`."""
    names = []
    for account in accounts:
        if account.role is role:
            names.append(account.name)
    return names


def count_roles(accounts):
    """Return how many accounts there are for each role."""
    counts = {}
    for account in accounts:
        counts[account.role] = counts.get(account.role, 0) + 1
    return counts
