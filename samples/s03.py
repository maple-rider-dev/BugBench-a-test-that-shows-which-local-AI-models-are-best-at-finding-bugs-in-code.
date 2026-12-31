def append_event(event, log=None):
    """Append `event` to `log`, or to a new list, and return the list."""
    if log is None:
        log = []
    log.append(event)
    return log


def replay(events, limit):
    """Return the last `limit` events in their original order."""
    if limit <= 0:
        return []
    log = None
    for event in events:
        log = append_event(event, log)
    if log is None:
        return []
    return log[-limit:]
