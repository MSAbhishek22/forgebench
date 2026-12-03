"""CartSathi-core: a small, working shopping-cart library.

This is the demonstration input repository for ForgeBench. It is a real,
working library with its own test suite — the factory generates
feature-development task packages against it.

Money is always integer cents. No floats anywhere near money.
"""

from dataclasses import dataclass

FREE_SHIPPING_THRESHOLD_CENTS = 10000
FLAT_SHIPPING_CENTS = 499

CATEGORIES = ("grocery", "electronics", "clothing", "books", "home")


@dataclass
class Item:
    sku: str
    name: str
    unit_price_cents: int
    qty: int
    category: str

    def line_total_cents(self):
        return self.unit_price_cents * self.qty


class Cart:
    """A shopping cart. Items are keyed by SKU."""

    def __init__(self):
        self._items = {}

    def add_item(self, sku, name, unit_price_cents, qty=1, category="grocery"):
        if qty <= 0:
            raise ValueError("qty must be positive")
        if unit_price_cents < 0:
            raise ValueError("unit_price_cents cannot be negative")
        if category not in CATEGORIES:
            raise ValueError("unknown category: %r" % (category,))
        if sku in self._items:
            existing = self._items[sku]
            if (existing.unit_price_cents != unit_price_cents
                    or existing.category != category):
                raise ValueError("conflicting item for sku %r" % (sku,))
            existing.qty += qty
        else:
            self._items[sku] = Item(sku, name, unit_price_cents, qty, category)

    def remove_item(self, sku):
        if sku not in self._items:
            raise KeyError(sku)
        del self._items[sku]

    def items(self):
        """All items, sorted by SKU so output is deterministic."""
        return [self._items[sku] for sku in sorted(self._items)]

    def item_count(self):
        return sum(it.qty for it in self._items.values())

    def subtotal_cents(self):
        return sum(it.line_total_cents() for it in self._items.values())

    def shipping_cents(self):
        """Base shipping rule: free at or above the threshold, else flat."""
        subtotal = self.subtotal_cents()
        if subtotal == 0 or subtotal >= FREE_SHIPPING_THRESHOLD_CENTS:
            return 0
        return FLAT_SHIPPING_CENTS

    def total_cents(self):
        return self.subtotal_cents() + self.shipping_cents()
