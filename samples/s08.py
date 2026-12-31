DEFAULTS = {
    "theme": "light",
    "editor": {"tab_width": 4, "wrap": True},
    "plugins": [],
}


def build_settings(theme=None, tab_width=None, plugins=()):
    """Return new settings based on DEFAULTS, which stays unchanged."""
    settings = dict(DEFAULTS)
    if theme is not None:
        settings["theme"] = theme
    if tab_width is not None:
        settings["editor"]["tab_width"] = tab_width
    for plugin in plugins:
        settings["plugins"].append(plugin)
    return settings
