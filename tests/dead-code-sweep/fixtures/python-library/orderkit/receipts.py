from orderkit.models import Order
from orderkit.pricing import total


def format_receipt(order: Order) -> str:
    """A plain-text receipt, one line per item."""
    lines = [f"{name:<20}{price / 100:>8.2f}" for name, price in order.items]
    lines.append(f"{'TOTAL':<20}{total(order) / 100:>8.2f}")
    return "\n".join(lines)
