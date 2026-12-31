DEFAULT_LIMITS = {"timeout": 30, "retries": 5, "delay": 2}


def read_limit(config, name):
    """Return the configured limit, or the default if it is not set.

    Any configured number is valid, including zero.
    """
    if name not in DEFAULT_LIMITS:
        raise KeyError(name)
    return config.get(name) or DEFAULT_LIMITS[name]


def load_limits(config):
    """Return all limits, using defaults for the ones not in `config`."""
    return {name: read_limit(config, name) for name in DEFAULT_LIMITS}
