import unittest

from cartsathi.cart import Cart


def make_cart(*rows):
    c = Cart()
    for sku, price, qty, cat in rows:
        c.add_item(sku, sku, price, qty, cat)
    return c

from cartsathi.reservations import (
    ReservationExpired, checkout_total_cents, is_active, reserve)

T0 = 1700000000
TTL = 1800


def _reserved():
    cart = make_cart(("A", 5000, 1, "grocery"))
    return reserve(cart, T0)


class TestReservations(unittest.TestCase):
    def test_expires_ts_is_created_plus_ttl(self):
        r = _reserved()
        self.assertEqual(r.expires_ts, T0 + TTL)

    def test_active_just_before_expiry(self):
        r = _reserved()
        self.assertTrue(is_active(r, T0 + TTL - 1))

    def test_expired_exactly_at_expiry(self):
        r = _reserved()
        self.assertFalse(is_active(r, T0 + TTL))

    def test_expired_after_expiry(self):
        r = _reserved()
        self.assertFalse(is_active(r, T0 + TTL + 3600))

    def test_checkout_while_active_returns_cart_total(self):
        r = _reserved()
        self.assertEqual(checkout_total_cents(r, T0 + 10), 5000 + 499)

    def test_checkout_at_expiry_raises(self):
        r = _reserved()
        with self.assertRaises(ReservationExpired):
            checkout_total_cents(r, T0 + TTL)


if __name__ == "__main__":
    unittest.main()
