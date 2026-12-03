import unittest

from cartsathi.cart import Cart


def make_cart(*rows):
    c = Cart()
    for sku, price, qty, cat in rows:
        c.add_item(sku, sku, price, qty, cat)
    return c

from cartsathi.discounts import discount_cents, discounted_total_cents

CODE = 'FEST15'


class TestDiscount(unittest.TestCase):
    def test_unknown_code_raises(self):
        cart = make_cart(("A", 2000, 1, "grocery"))
        with self.assertRaises(ValueError):
            discount_cents(cart, "NOPE")

    def test_below_threshold_no_discount(self):
        cart = make_cart(("A", 1999, 1, "grocery"))
        self.assertEqual(discount_cents(cart, CODE), 0)
        self.assertEqual(discounted_total_cents(cart, CODE), 2498)

    def test_at_threshold_discount_applies(self):
        cart = make_cart(("A", 2000, 1, 'books'))
        self.assertEqual(discount_cents(cart, CODE), 300)

    def test_percent_rounds_half_up(self):
        cart = make_cart(("A", 2004, 1, 'books'))
        self.assertEqual(discount_cents(cart, CODE), 301)

    def test_discount_is_capped(self):
        cart = make_cart(("A", 16670, 1, 'books'))
        self.assertEqual(discount_cents(cart, CODE), 2500)

    def test_only_eligible_categories_discounted(self):
        cart = make_cart(("IN", 1000, 1, 'books'),
                         ("OUT", 3000, 1, 'grocery'))
        self.assertEqual(discount_cents(cart, CODE), 150)

    def test_ineligible_only_cart_gets_no_discount(self):
        cart = make_cart(("OUT", 2000, 1, 'grocery'))
        self.assertEqual(discount_cents(cart, CODE), 0)

    def test_shipping_charged_on_discounted_subtotal(self):
        cart = make_cart(("A", 10000, 1, 'books'))
        self.assertEqual(discounted_total_cents(cart, CODE), 8999)


if __name__ == "__main__":
    unittest.main()
