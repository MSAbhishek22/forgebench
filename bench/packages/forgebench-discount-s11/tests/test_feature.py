import unittest

from cartsathi.cart import Cart


def make_cart(*rows):
    c = Cart()
    for sku, price, qty, cat in rows:
        c.add_item(sku, sku, price, qty, cat)
    return c

from cartsathi.discounts import discount_cents, discounted_total_cents

CODE = 'DEAL25'


class TestDiscount(unittest.TestCase):
    def test_unknown_code_raises(self):
        cart = make_cart(("A", 5000, 1, "grocery"))
        with self.assertRaises(ValueError):
            discount_cents(cart, "NOPE")

    def test_below_threshold_no_discount(self):
        cart = make_cart(("A", 4999, 1, "grocery"))
        self.assertEqual(discount_cents(cart, CODE), 0)
        self.assertEqual(discounted_total_cents(cart, CODE), 5498)

    def test_at_threshold_discount_applies(self):
        cart = make_cart(("A", 5000, 1, 'grocery'))
        self.assertEqual(discount_cents(cart, CODE), 1250)

    def test_percent_rounds_half_up(self):
        cart = make_cart(("A", 5002, 1, 'grocery'))
        self.assertEqual(discount_cents(cart, CODE), 1251)

    def test_discount_is_capped(self):
        cart = make_cart(("A", 6002, 1, 'grocery'))
        self.assertEqual(discount_cents(cart, CODE), 1500)

    def test_shipping_charged_on_discounted_subtotal(self):
        cart = make_cart(("A", 10000, 1, 'grocery'))
        self.assertEqual(discounted_total_cents(cart, CODE), 8999)


if __name__ == "__main__":
    unittest.main()
