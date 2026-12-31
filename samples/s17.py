def make_handlers(names):
    """Return a dict of functions that prefix a message with their name."""
    handlers = {}
    for name in names:
        handlers[name] = lambda message, name=name: f"{name}: {message}"
    return handlers


def dispatch(handlers, name, message):
    """Call the named handler, or return the message if there is none."""
    handler = handlers.get(name)
    if handler is None:
        return message
    return handler(message)
