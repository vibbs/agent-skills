from orderkit.models import Order


def handle_created(order: Order) -> Order:
    order.status = "open"
    return order


def handle_cancelled(order: Order) -> Order:
    order.status = "cancelled"
    return order


def handle_refunded(order: Order) -> Order:
    order.status = "refunded"
    return order
