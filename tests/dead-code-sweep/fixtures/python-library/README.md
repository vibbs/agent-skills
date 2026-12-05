# orderkit

Small helpers for pricing orders and reacting to order events.

```python
from orderkit import Order, total, format_receipt

order = Order(items=[("tea", 450), ("cup", 1200)], coupon="WELCOME10")
print(format_receipt(order))
```

Run the tests with `python3 -m unittest discover -s tests`.
