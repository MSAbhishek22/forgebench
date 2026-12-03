import unittest

from cartsathi.cart import Cart


def make_cart(*rows):
    c = Cart()
    for sku, price, qty, cat in rows:
        c.add_item(sku, sku, price, qty, cat)
    return c

from cartsathi.shipping_tiers import tiered_shipping_cents, tiered_total_cents


class TestTieredShipping(unittest.TestCase):
    def test_empty_cart_free(self):
        self.assertEqual(tiered_shipping_cents(make_cart()), 0)

    def test_lowest_band(self):
        cart = make_cart(("A", 4000, 1, 'grocery'))
        self.assertEqual(tiered_shipping_cents(cart), 699)

    def test_just_below_mid_band(self):
        cart = make_cart(("A", 4999, 1, 'grocery'))
        self.assertEqual(tiered_shipping_cents(cart), 699)

    def test_at_mid_band(self):
        cart = make_cart(("A", 5000, 1, 'grocery'))
        self.assertEqual(tiered_shipping_cents(cart), 299)

    def test_just_below_top_band(self):
        cart = make_cart(("A", 14999, 1, 'grocery'))
        self.assertEqual(tiered_shipping_cents(cart), 299)

    def test_at_top_band(self):
        cart = make_cart(("A", 15000, 1, 'grocery'))
        self.assertEqual(tiered_shipping_cents(cart), 0)

    def test_oversize_surcharge_per_unit(self):
        cart = make_cart(("A", 1000, 3, 'electronics'))
        self.assertEqual(tiered_shipping_cents(cart), 1299)

    def test_other_category_has_no_surcharge(self):
        cart = make_cart(("A", 1000, 3, 'grocery'))
        self.assertEqual(tiered_shipping_cents(cart), 699)

    def test_total_is_subtotal_plus_shipping(self):
        cart = make_cart(("A", 5000, 1, 'electronics'))
        self.assertEqual(tiered_total_cents(cart), 5499)


if __name__ == "__main__":
    unittest.main()
