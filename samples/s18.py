def parse_release(line):
    """Turn 'name 1.2.3' into a (name, version) pair of strings."""
    name, version = line.split()
    return name, version


def newest_first(versions):
    """Sort versions such as '1.10.2' from the newest to the oldest."""
    return sorted(versions, key=lambda v: v.split("."), reverse=True)


def latest_release(lines, name):
    """Return the highest version listed for `name`, or None."""
    versions = []
    for line in lines:
        release_name, version = parse_release(line)
        if release_name == name:
            versions.append(version)
    if not versions:
        return None
    return newest_first(versions)[0]
