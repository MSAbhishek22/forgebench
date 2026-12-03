"""Family: cart reservations with an expiry time (cart expiry timers).

Public API (module cartsathi/reservations.py):
    reserve(cart, now_ts) -> Reservation
    is_active(reservation, now_ts) -> bool
    checkout_total_cents(reservation, now_ts) -> int
    ReservationExpired (exception)
"""
from .common import TEST_PREAMBLE

FAMILY_ID = "expiry"
MODULE = "reservations"
TITLE = "Cart reservations with an expiry timer"


def draw_params(rng):
    return {"ttl_seconds": rng.choice([600, 900, 1800])}


def requirements(p):
    return [
        "The module `cartsathi/reservations.py` provides `reserve(cart, "
        "now_ts)`, `is_active(reservation, now_ts)`, "
        "`checkout_total_cents(reservation, now_ts)` and the exception "
        "`ReservationExpired`.",
        "A reservation holds its cart for exactly %d seconds from the "
        "moment it is created: `reservation.expires_ts == created + %d`."
        % (p["ttl_seconds"], p["ttl_seconds"]),
        "The reservation is active strictly before `expires_ts`. At "
        "exactly `expires_ts` it is already expired.",
        "`checkout_total_cents` returns the cart's total (the repo's base "
        "total: subtotal + base shipping) while the reservation is active.",
        "Calling `checkout_total_cents` at or after `expires_ts` raises "
        "`ReservationExpired`.",
        "All times are integer epoch seconds passed in by the caller; the "
        "module never reads the wall clock.",
    ]


def render_impl(p):
    return '''"""Cart reservations (ForgeBench reference implementation)."""

TTL_SECONDS = %(ttl)d


class ReservationExpired(Exception):
    """Raised when checking out with an expired reservation."""


class Reservation:
    def __init__(self, cart, created_ts):
        self.cart = cart
        self.created_ts = created_ts
        self.expires_ts = created_ts + TTL_SECONDS  # M:ttl


def reserve(cart, now_ts):
    return Reservation(cart, now_ts)


def is_active(reservation, now_ts):
    return now_ts < reservation.expires_ts  # M:boundary


def checkout_total_cents(reservation, now_ts):
    if not is_active(reservation, now_ts):
        raise ReservationExpired("reservation expired")  # M:raise
    return reservation.cart.total_cents()
''' % {"ttl": p["ttl_seconds"]}


def render_tests(p):
    ttl = p["ttl_seconds"]
    t0 = 1700000000
    return TEST_PREAMBLE + '''from cartsathi.reservations import (
    ReservationExpired, checkout_total_cents, is_active, reserve)

T0 = %(t0)d
TTL = %(ttl)d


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
''' % {"t0": t0, "ttl": ttl}


def mutant_defs(p):
    return [
        {"name": "expiry_boundary_inclusive", "marker": "# M:boundary",
         "old": "now_ts < reservation.expires_ts",
         "new": "now_ts <= reservation.expires_ts",
         "rule": "at exactly expires_ts the reservation is already expired"},
        {"name": "ttl_extended", "marker": "# M:ttl",
         "old": "created_ts + TTL_SECONDS",
         "new": "created_ts + TTL_SECONDS + 60",
         "rule": "the hold lasts exactly the stated TTL"},
        {"name": "expired_checkout_allowed", "marker": "# M:raise",
         "old": 'raise ReservationExpired("reservation expired")',
         "new": "return reservation.cart.total_cents()",
         "rule": "checkout after expiry raises ReservationExpired"},
    ]
