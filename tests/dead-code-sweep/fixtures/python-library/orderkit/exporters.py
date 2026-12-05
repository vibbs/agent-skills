import csv
import io

from orderkit.models import Order


class CsvExporter:
    """Writes an order as CSV. Loaded by name from config/plugins.yaml."""

    def export(self, order: Order) -> str:
        out = io.StringIO()
        writer = csv.writer(out)
        writer.writerow(["item", "price_cents"])
        writer.writerows(order.items)
        return out.getvalue()
