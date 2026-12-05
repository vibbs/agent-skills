import os
from decimal import Decimal

from orderkit.models import Order

COUPONS = {"WELCOME10": 10, "VIP20": 20}


def total(order: Order) -> int:
    """Order total in cents, after any coupon."""
    subtotal = sum(price for _, price in order.items)
    return _apply_discount(subtotal, order.coupon)


def _apply_discount(subtotal: int, coupon) -> int:
    percent = COUPONS.get(coupon, 0)
    return subtotal - (subtotal * percent) // 100


def _legacy_round(amount: int) -> int:
    # Rounded to the nearest 5 cents for the old cash-only checkout.
    remainder = amount % 5
    if remainder >= 3:
        return amount + (5 - remainder)
    return amount - remainder


def _debug_dump(order: Order) -> str:  # keep: called by hand from the REPL when debugging
    lines = [f"{name}: {price}" for name, price in order.items]
    lines.append(f"coupon: {order.coupon}")
    return "\n".join(lines)
