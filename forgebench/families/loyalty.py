"""Family: loyalty points — earn per spend block, redeem with a cap.

Public API (module cartsathi/loyalty.py):
    earn_points(cart) -> int
    redeem_discount_cents(cart, points_balance, points_to_redeem) -> int
    redeem_total_cents(cart, points_balance, points_to_redeem) -> int
"""
from .common import TEST_PREAMBLE, find_price, shipping_on

FAMILY_ID = "loyalty"
MODULE = "loyalty"
TITLE = "Loyalty points with earn blocks and a redemption cap"


def draw_params(rng):
    return {
        "earn_block_cents": rng.choice([500, 1000]),
        "point_value_cents": rng.choice([25, 50]),
        "max_redeem_percent": rng.choice([20, 30, 50]),
    }


def requirements(p):
    return [
        "The module `cartsathi/loyalty.py` provides `earn_points(cart)`, "
        "`redeem_discount_cents(cart, points_balance, points_to_redeem)` and "
        "`redeem_total_cents(cart, points_balance, points_to_redeem)`.",
        "Earning: a cart earns 1 point per complete %d cents of its "
        "subtotal (shipping is not counted). A part-block earns nothing."
        % p["earn_block_cents"],
        "Redeeming: each point is worth %d cents." % p["point_value_cents"],
        "The redemption discount is capped at %d%% of the cart subtotal."
        % p["max_redeem_percent"],
        "Redeeming more points than the balance, or a negative number of "
        "points, raises `ValueError`.",
        "`redeem_total_cents` returns subtotal - redemption discount + "
        "shipping, where shipping follows the repo's base rule applied to "
        "the discounted subtotal (free when that amount is 0 or at least "
        "10000 cents, otherwise 499 cents).",
    ]


def render_impl(p):
    return '''"""Loyalty points (ForgeBench reference implementation)."""
from cartsathi.cart import FLAT_SHIPPING_CENTS, FREE_SHIPPING_THRESHOLD_CENTS

EARN_BLOCK_CENTS = %(block)d
POINT_VALUE_CENTS = %(value)d
MAX_REDEEM_PERCENT = %(maxpct)d


def _shipping_on(amount_cents):
    if amount_cents == 0 or amount_cents >= FREE_SHIPPING_THRESHOLD_CENTS:
        return 0
    return FLAT_SHIPPING_CENTS


def earn_points(cart):
    return cart.subtotal_cents() // EARN_BLOCK_CENTS  # M:earn


def redeem_discount_cents(cart, points_balance, points_to_redeem):
    if points_to_redeem < 0:
        raise ValueError("points_to_redeem cannot be negative")
    if points_to_redeem > points_balance:
        raise ValueError("not enough points")  # M:balance
    cap = (cart.subtotal_cents() * MAX_REDEEM_PERCENT) // 100  # M:cap
    return min(points_to_redeem * POINT_VALUE_CENTS, cap)


def redeem_total_cents(cart, points_balance, points_to_redeem):
    discount = redeem_discount_cents(cart, points_balance, points_to_redeem)
    rest = cart.subtotal_cents() - discount
    return rest + _shipping_on(rest)
''' % {"block": p["earn_block_cents"], "value": p["point_value_cents"],
       "maxpct": p["max_redeem_percent"]}


def render_tests(p):
    block = p["earn_block_cents"]
    value = p["point_value_cents"]
    maxpct = p["max_redeem_percent"]
    # A subtotal where the cap binds well below the points' face value.
    cap_subtotal = find_price(
        lambda v: v >= 2000 and (v * maxpct) // 100 >= value, 2000)
    cap_amount = (cap_subtotal * maxpct) // 100
    rich_points = cap_amount // value + 50  # face value far above the cap
    # A total case under the cap.
    plain_subtotal = 4000
    plain_points = 4
    plain_discount = min(plain_points * value,
                         (plain_subtotal * maxpct) // 100)
    plain_rest = plain_subtotal - plain_discount
    plain_total = plain_rest + shipping_on(plain_rest)
    return TEST_PREAMBLE + '''from cartsathi.loyalty import (
    earn_points, redeem_discount_cents, redeem_total_cents)


class TestLoyalty(unittest.TestCase):
    def test_earn_below_one_block_is_zero(self):
        cart = make_cart(("A", %(block_minus)d, 1, "grocery"))
        self.assertEqual(earn_points(cart), 0)

    def test_earn_exact_blocks(self):
        cart = make_cart(("A", %(block)d, 3, "grocery"))
        self.assertEqual(earn_points(cart), 3)

    def test_earn_ignores_shipping(self):
        # Subtotal is just under a block; with shipping the total passes
        # it, but shipping must not earn points.
        cart = make_cart(("A", %(block_minus)d, 1, "grocery"))
        self.assertEqual(cart.total_cents() >= %(block)d, True)
        self.assertEqual(earn_points(cart), 0)

    def test_redeem_within_cap(self):
        cart = make_cart(("A", %(plain_subtotal)d, 1, "books"))
        self.assertEqual(
            redeem_discount_cents(cart, 100, %(plain_points)d),
            %(plain_discount)d)

    def test_redeem_hits_cap(self):
        cart = make_cart(("A", %(cap_subtotal)d, 1, "books"))
        self.assertEqual(
            redeem_discount_cents(cart, %(rich)d, %(rich)d), %(cap_amount)d)

    def test_redeem_more_than_balance_raises(self):
        cart = make_cart(("A", %(plain_subtotal)d, 1, "books"))
        with self.assertRaises(ValueError):
            redeem_discount_cents(cart, 5, 6)

    def test_redeem_negative_raises(self):
        cart = make_cart(("A", %(plain_subtotal)d, 1, "books"))
        with self.assertRaises(ValueError):
            redeem_discount_cents(cart, 5, -1)

    def test_redeem_total(self):
        cart = make_cart(("A", %(plain_subtotal)d, 1, "books"))
        self.assertEqual(
            redeem_total_cents(cart, 100, %(plain_points)d), %(plain_total)d)


if __name__ == "__main__":
    unittest.main()
''' % {
        "block": block, "block_minus": block - 1,
        "plain_subtotal": plain_subtotal, "plain_points": plain_points,
        "plain_discount": plain_discount, "plain_total": plain_total,
        "cap_subtotal": cap_subtotal, "cap_amount": cap_amount,
        "rich": rich_points,
    }


def mutant_defs(p):
    return [
        {"name": "balance_check_dropped", "marker": "# M:balance",
         "old": 'raise ValueError("not enough points")', "new": "pass",
         "rule": "redeeming more than the balance raises ValueError"},
        {"name": "earn_counts_shipping", "marker": "# M:earn",
         "old": "cart.subtotal_cents() // EARN_BLOCK_CENTS",
         "new": "cart.total_cents() // EARN_BLOCK_CENTS",
         "rule": "points are earned on the subtotal only, not shipping"},
        {"name": "redemption_cap_removed", "marker": "# M:cap",
         "old": "cap = (cart.subtotal_cents() * MAX_REDEEM_PERCENT) // 100",
         "new": "cap = cart.subtotal_cents()",
         "rule": "the redemption discount is capped at a percent of subtotal"},
    ]
