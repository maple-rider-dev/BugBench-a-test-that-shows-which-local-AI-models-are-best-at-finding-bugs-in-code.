import copy

BASE = {
    "retries": 3,
    "headers": {"accept": "json"},
}


def request_options(headers=None, retries=None):
    """Return new options based on BASE, which stays unchanged.

    `retries` may be 0 to turn retries off.
    """
    options = copy.deepcopy(BASE)
    if headers:
        options["headers"].update(headers)
    if retries is not None:
        options["retries"] = retries
    return options
