import unittest

from orderkit import Order
from orderkit.dispatch import dispatch
from orderkit.loader import load_exporter


class DispatchTests(unittest.TestCase):
    def test_routes_each_event(self):
        for event, status in [("created", "open"), ("cancelled", "cancelled"), ("refunded", "refunded")]:
            self.assertEqual(dispatch(event, Order()).status, status)

    def test_unknown_event(self):
        with self.assertRaises(ValueError):
            dispatch("teleported", Order())


class LoaderTests(unittest.TestCase):
    def test_loads_configured_exporter(self):
        exporter = load_exporter()
        self.assertIn("tea,450", exporter.export(Order(items=[("tea", 450)])))


if __name__ == "__main__":
    unittest.main()
