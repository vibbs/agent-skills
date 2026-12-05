from orderkit import handlers
from orderkit.models import Order


def dispatch(event: str, order: Order) -> Order:
    """Route an event such as "created" to its handler in orderkit.handlers."""
    handler = getattr(handlers, f"handle_{event}", None)
    if handler is None:
        raise ValueError(f"no handler for event {event!r}")
    return handler(order)
