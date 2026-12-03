"""Base test suite for CartSathi-core. Must keep passing on every
generated task package (ForgeBench gate G4 carries this suite in as
the regression suite)."""
import unittest

from cartsathi.cart import Cart


def cart_with(*rows):
    c = Cart()
    for sku, price, qty, cat in rows:
        c.add_item(sku, sku, price, qty, cat)
    return c


class TestCartBasics(unittest.TestCase):
    def test_empty_cart(self):
        c = Cart()
        self.assertEqual(c.subtotal_cents(), 0)
        self.assertEqual(c.shipping_cents(), 0)
        self.assertEqual(c.total_cents(), 0)
        self.assertEqual(c.item_count(), 0)

    def test_add_and_subtotal(self):
        c = cart_with(("A", 250, 2, "grocery"), ("B", 100, 3, "books"))
        self.assertEqual(c.subtotal_cents(), 800)
        self.assertEqual(c.item_count(), 5)

    def test_add_same_sku_merges_qty(self):
        c = Cart()
        c.add_item("A", "A", 100, 1, "grocery")
        c.add_item("A", "A", 100, 2, "grocery")
        self.assertEqual(c.item_count(), 3)
        self.assertEqual(c.subtotal_cents(), 300)

    def test_add_conflicting_price_rejected(self):
        c = Cart()
        c.add_item("A", "A", 100, 1, "grocery")
        with self.assertRaises(ValueError):
            c.add_item("A", "A", 150, 1, "grocery")

    def test_add_bad_qty_rejected(self):
        c = Cart()
        with self.assertRaises(ValueError):
            c.add_item("A", "A", 100, 0, "grocery")

    def test_add_unknown_category_rejected(self):
        c = Cart()
        with self.assertRaises(ValueError):
            c.add_item("A", "A", 100, 1, "toys")

    def test_remove_item(self):
        c = cart_with(("A", 100, 1, "grocery"), ("B", 200, 1, "books"))
        c.remove_item("A")
        self.assertEqual(c.subtotal_cents(), 200)
        with self.assertRaises(KeyError):
            c.remove_item("A")

    def test_items_sorted_by_sku(self):
        c = cart_with(("B", 100, 1, "books"), ("A", 100, 1, "grocery"))
        self.assertEqual([it.sku for it in c.items()], ["A", "B"])


class TestShippingRule(unittest.TestCase):
    def test_below_threshold_flat_fee(self):
        c = cart_with(("A", 9999, 1, "grocery"))
        self.assertEqual(c.shipping_cents(), 499)
        self.assertEqual(c.total_cents(), 9999 + 499)

    def test_at_threshold_free(self):
        c = cart_with(("A", 10000, 1, "grocery"))
        self.assertEqual(c.shipping_cents(), 0)
        self.assertEqual(c.total_cents(), 10000)

    def test_above_threshold_free(self):
        c = cart_with(("A", 25000, 1, "electronics"))
        self.assertEqual(c.shipping_cents(), 0)


if __name__ == "__main__":
    unittest.main()
