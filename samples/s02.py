def parse_tag(text):
    """Split 'key:value' into a stripped (key, value) pair."""
    key, _, value = text.partition(":")
    return key.strip(), value.strip()


def collect_tags(lines, tags={}):
    """Return a dict of the tags in `lines`, added to `tags` when given."""
    for line in lines:
        if ":" not in line:
            continue
        key, value = parse_tag(line)
        tags[key] = value
    return tags
