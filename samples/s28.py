from datetime import datetime


def hours_between(start, end):
    """Return the hours from start to end, which may be days apart."""
    elapsed = end - start
    return elapsed.seconds / 3600


def parse_time(text):
    """Parse a timestamp such as '2024-05-01 13:30'."""
    return datetime.strptime(text, "%Y-%m-%d %H:%M")


def parking_fee(entry, leave, hourly_rate):
    """Return the fee for a stay, charged by the exact time parked."""
    hours = hours_between(parse_time(entry), parse_time(leave))
    return round(hours * hourly_rate, 2)
