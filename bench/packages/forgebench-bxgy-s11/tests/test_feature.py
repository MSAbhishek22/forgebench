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
        cart = make_cart(("S0", 100, 1, 'home'), ("S1", 200, 1, 'home'), ("S2", 300, 1, 'home'), ("S3", 400, 1, 'home'), ("S4", 500, 1, 'home'))
        self.assertEqual(bundle_discount_cents(cart), 300)

    def test_one_short_of_group_nothing_free(self):
        cart = make_cart(("A", 500, 4, 'home'))
        self.assertEqual(bundle_discount_cents(cart), 0)

    def test_two_groups(self):
        cart = make_cart(("A", 400, 10, 'home'))
        self.assertEqual(bundle_discount_cents(cart), 1600)

    def test_other_category_never_counts(self):
        cart = make_cart(("A", 500, 5, 'grocery'))
        self.assertEqual(bundle_discount_cents(cart), 0)

    def test_leftover_units_paid_in_full(self):
        cart = make_cart(("A", 200, 6, 'home'))
        self.assertEqual(bundle_discount_cents(cart), 400)

    def test_total_uses_discounted_subtotal_for_shipping(self):
        cart = make_cart(("A", 3000, 5, 'home'))
        self.assertEqual(bundle_total_cents(cart), 9499)


if __name__ == "__main__":
    unittest.main()
