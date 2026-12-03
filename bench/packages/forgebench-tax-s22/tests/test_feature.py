import unittest

from cartsathi.cart import Cart


def make_cart(*rows):
    c = Cart()
    for sku, price, qty, cat in rows:
        c.add_item(sku, sku, price, qty, cat)
    return c

from cartsathi.taxes import tax_cents, taxed_total_cents


class TestTaxes(unittest.TestCase):
    def test_rated_category(self):
        cart = make_cart(("A", 10000, 1, 'electronics'))
        self.assertEqual(tax_cents(cart), 2800)

    def test_unrated_category_uses_default(self):
        cart = make_cart(("A", 10000, 1, 'clothing'))
        self.assertEqual(tax_cents(cart), 500)

    def test_qty_multiplies_line_before_tax(self):
        cart = make_cart(("A", 1000, 3, 'electronics'))
        self.assertEqual(tax_cents(cart), 840)

    def test_tax_rounds_half_up_per_line(self):
        cart = make_cart(("A", 102, 1, 'electronics'))
        self.assertEqual(tax_cents(cart), 29)

    def test_multi_category_sum(self):
        cart = make_cart(("S0", 1000, 1, 'electronics'), ("S1", 1000, 1, 'grocery'), ("S2", 1000, 1, 'home'))
        self.assertEqual(tax_cents(cart), 510)

    def test_total_is_subtotal_plus_tax_plus_base_shipping(self):
        cart = make_cart(("A", 5000, 1, 'electronics'))
        self.assertEqual(taxed_total_cents(cart), 6899)


if __name__ == "__main__":
    unittest.main()
