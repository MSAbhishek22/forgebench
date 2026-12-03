import unittest

from cartsathi.cart import Cart


def make_cart(*rows):
    c = Cart()
    for sku, price, qty, cat in rows:
        c.add_item(sku, sku, price, qty, cat)
    return c

from cartsathi.bundles import bundle_discount_cents, bundle_total_cents


class TestBundles(unittest.TestCase):
    def test_full_group_cheapest_free(self):
        cart = make_cart(("S0", 100, 1, 'electronics'), ("S1", 200, 1, 'electronics'), ("S2", 300, 1, 'electronics'))
        self.assertEqual(bundle_discount_cents(cart), 100)

    def test_one_short_of_group_nothing_free(self):
        cart = make_cart(("A", 500, 2, 'electronics'))
        self.assertEqual(bundle_discount_cents(cart), 0)

    def test_two_groups(self):
        cart = make_cart(("A", 400, 6, 'electronics'))
        self.assertEqual(bundle_discount_cents(cart), 800)

    def test_other_category_never_counts(self):
        cart = make_cart(("A", 500, 3, 'grocery'))
        self.assertEqual(bundle_discount_cents(cart), 0)

    def test_leftover_units_paid_in_full(self):
        cart = make_cart(("A", 200, 4, 'electronics'))
        self.assertEqual(bundle_discount_cents(cart), 200)

    def test_total_uses_discounted_subtotal_for_shipping(self):
        cart = make_cart(("A", 3000, 3, 'electronics'))
        self.assertEqual(bundle_total_cents(cart), 6499)


if __name__ == "__main__":
    unittest.main()
