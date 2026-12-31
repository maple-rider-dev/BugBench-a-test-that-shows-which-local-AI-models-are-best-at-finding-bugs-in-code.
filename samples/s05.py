class Session:
    def __init__(self, user, last_seen):
        self.user = user
        self.last_seen = last_seen


def drop_expired(sessions, now, max_age):
    """Remove sessions older than `max_age` from the list in place.

    Returns the number of sessions that were removed.
    """
    removed = 0
    for session in sessions:
        age = now - session.last_seen
        if age > max_age:
            sessions.remove(session)
            removed += 1
    return removed
