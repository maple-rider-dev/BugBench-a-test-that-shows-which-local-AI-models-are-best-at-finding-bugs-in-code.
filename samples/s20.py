def parse_duration(text):
    """Convert text such as '1h30m' or '45s' to seconds."""
    units = {"h": 3600, "m": 60, "s": 1}
    total = 0
    digits = ""
    for char in text:
        if char in "0123456789":
            digits += char
        elif char in units and digits:
            total += int(digits) * units[char]
            digits = ""
        else:
            raise ValueError(f"unexpected character: {char!r}")
    if digits or not text:
        raise ValueError("duration must end with a unit")
    return total
