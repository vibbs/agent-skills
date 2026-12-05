from dataclasses import dataclass, field
from typing import List, Optional, Tuple


@dataclass
class Order:
    items: List[Tuple[str, int]] = field(default_factory=list)
    coupon: Optional[str] = None
    status: str = "new"
