import posixpath


def resolve_upload(root, name):
    """Return the normalized path of `name` inside the `root` folder.

    `root` is an absolute path other than '/'. Raises PermissionError if
    the result would be outside `root`.
    """
    root = posixpath.normpath(root)
    path = posixpath.normpath(posixpath.join(root, name))
    if not path.startswith(root):
        raise PermissionError(name)
    return path


def resolve_all(root, names):
    """Resolve several names, skipping the ones that are not allowed."""
    paths = []
    for name in names:
        try:
            paths.append(resolve_upload(root, name))
        except PermissionError:
            continue
    return paths
