import unittest

from orderkit import Order, total


class TotalTests(unittest.TestCase):
    def test_sums_items(self):
        self.assertEqual(total(Order(items=[("tea", 450), ("cup", 1200)])), 1650)

    def test_applies_coupon(self):
        order = Order(items=[("tea", 1000)], coupon="WELCOME10")
        self.assertEqual(total(order), 900)

    def test_unknown_coupon_is_ignored(self):
        order = Order(items=[("tea", 1000)], coupon="NOPE")
        self.assertEqual(total(order), 1000)


if __name__ == "__main__":
    unittest.main()
