import unittest

from cartsathi.cart import Cart


def make_cart(*rows):
    c = Cart()
    for sku, price, qty, cat in rows:
        c.add_item(sku, sku, price, qty, cat)
    return c

from cartsathi.loyalty import (
    earn_points, redeem_discount_cents, redeem_total_cents)


class TestLoyalty(unittest.TestCase):
    def test_earn_below_one_block_is_zero(self):
        cart = make_cart(("A", 999, 1, "grocery"))
        self.assertEqual(earn_points(cart), 0)

    def test_earn_exact_blocks(self):
        cart = make_cart(("A", 1000, 3, "grocery"))
        self.assertEqual(earn_points(cart), 3)

    def test_earn_ignores_shipping(self):
        # Subtotal is just under a block; with shipping the total passes
        # it, but shipping must not earn points.
        cart = make_cart(("A", 999, 1, "grocery"))
        self.assertEqual(cart.total_cents() >= 1000, True)
        self.assertEqual(earn_points(cart), 0)

    def test_redeem_within_cap(self):
        cart = make_cart(("A", 4000, 1, "books"))
        self.assertEqual(
            redeem_discount_cents(cart, 100, 4),
            200)

    def test_redeem_hits_cap(self):
        cart = make_cart(("A", 2000, 1, "books"))
        self.assertEqual(
            redeem_discount_cents(cart, 62, 62), 600)

    def test_redeem_more_than_balance_raises(self):
        cart = make_cart(("A", 4000, 1, "books"))
        with self.assertRaises(ValueError):
            redeem_discount_cents(cart, 5, 6)

    def test_redeem_negative_raises(self):
        cart = make_cart(("A", 4000, 1, "books"))
        with self.assertRaises(ValueError):
            redeem_discount_cents(cart, 5, -1)

    def test_redeem_total(self):
        cart = make_cart(("A", 4000, 1, "books"))
        self.assertEqual(
            redeem_total_cents(cart, 100, 4), 4299)


if __name__ == "__main__":
    unittest.main()
