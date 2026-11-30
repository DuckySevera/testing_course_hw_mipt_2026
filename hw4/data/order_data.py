from decimal import Decimal
from typing import Any


UNIT_PRICES: dict[str, Decimal] = {
    "SMALL": Decimal("8.00"),
    "MEDIUM": Decimal("10.00"),
    "LARGE": Decimal("12.00"),
}

CENTER_ADDRESS: dict[str, Any] = {
    "city": "Amsterdam",
    "street": "Damrak",
    "house": "1",
    "apartment": "12",
    "postcode": "1012",
}

OUTSKIRTS_ADDRESS: dict[str, Any] = {
    "city": "Amsterdam",
    "street": "Zuidoostlaan",
    "house": "44B",
    "apartment": None,
    "postcode": "2500",
}

DEFAULT_ITEMS: list[dict[str, Any]] = [
    {"name": "Margherita", "size": "MEDIUM", "qty": 2},
    {"name": "Pepperoni", "size": "LARGE", "qty": 1},
]


def build_order_payload(
    *,
    address: dict[str, Any] | None = None,
    items: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    return {
        "address": dict(CENTER_ADDRESS) if address is None else address,
        "items": [dict(item) for item in DEFAULT_ITEMS] if items is None else items,
    }


PRICING_CASES = [
    (
        "single-small",
        [{"name": "Marinara", "size": "SMALL", "qty": 1}],
        Decimal("8.00"),
    ),
    (
        "multiple-medium",
        [{"name": "Margherita", "size": "MEDIUM", "qty": 3}],
        Decimal("30.00"),
    ),
    (
        "mixed-sizes",
        [
            {"name": "Marinara", "size": "SMALL", "qty": 2},
            {"name": "Margherita", "size": "MEDIUM", "qty": 1},
            {"name": "Diavola", "size": "LARGE", "qty": 2},
        ],
        Decimal("50.00"),
    ),
    (
        "lowercase-size-accepted",
        [{"name": "Quattro Formaggi", "size": "large", "qty": 2}],
        Decimal("24.00"),
    ),
]

DELIVERY_ZONE_CASES = [
    ("postcode-10xx-center", "1012", "CENTER"),
    ("postcode-11xx-center", "1105", "CENTER"),
    ("postcode-25xx-outskirts", "2500", "OUTSKIRTS"),
    ("postcode-99xx-outskirts", "9999", "OUTSKIRTS"),
]

INVALID_ORDER_PAYLOADS = [
    ("empty-items", {"address": CENTER_ADDRESS, "items": []}),
    ("missing-items", {"address": CENTER_ADDRESS}),
    ("missing-address", {"items": DEFAULT_ITEMS}),
    ("blank-city", {"address": {**CENTER_ADDRESS, "city": "   "}, "items": DEFAULT_ITEMS}),
    ("blank-street", {"address": {**CENTER_ADDRESS, "street": ""}, "items": DEFAULT_ITEMS}),
    ("blank-house", {"address": {**CENTER_ADDRESS, "house": ""}, "items": DEFAULT_ITEMS}),
    ("blank-postcode", {"address": {**CENTER_ADDRESS, "postcode": "  "}, "items": DEFAULT_ITEMS}),
    (
        "blank-item-name",
        {"address": CENTER_ADDRESS, "items": [{"name": " ", "size": "MEDIUM", "qty": 1}]},
    ),
    (
        "unknown-size",
        {"address": CENTER_ADDRESS, "items": [{"name": "Margherita", "size": "GIANT", "qty": 1}]},
    ),
    (
        "zero-qty",
        {"address": CENTER_ADDRESS, "items": [{"name": "Margherita", "size": "MEDIUM", "qty": 0}]},
    ),
    (
        "negative-qty",
        {"address": CENTER_ADDRESS, "items": [{"name": "Margherita", "size": "MEDIUM", "qty": -2}]},
    ),
]

FORBIDDEN_TRANSITIONS = [
    ("CREATED-to-COOKING", [], "COOKING"),
    ("CREATED-to-DELIVERED", [], "DELIVERED"),
    ("PAID-to-OUT_FOR_DELIVERY", ["PAID"], "OUT_FOR_DELIVERY"),
    ("COOKING-to-PAID", ["PAID", "COOKING"], "PAID"),
    ("OUT_FOR_DELIVERY-to-CANCELLED", ["PAID", "COOKING", "OUT_FOR_DELIVERY"], "CANCELLED"),
    ("DELIVERED-to-PAID", ["PAID", "COOKING", "OUT_FOR_DELIVERY", "DELIVERED"], "PAID"),
    ("CANCELLED-to-PAID", ["CANCELLED"], "PAID"),
]
