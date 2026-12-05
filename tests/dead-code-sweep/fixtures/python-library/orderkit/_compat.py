"""Helpers for the 0.1 order format, which stored prices as floats."""


def cents_from_float(price: float) -> int:
    return int(round(price * 100))


def upgrade_items(items):
    return [(name, cents_from_float(price)) for name, price in items]
