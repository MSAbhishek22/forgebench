"""Family: buy-X-get-Y bundles on one category.

Public API (module cartsathi/bundles.py):
    bundle_discount_cents(cart) -> int
    bundle_total_cents(cart) -> int
"""
from .common import TEST_PREAMBLE, shipping_on

FAMILY_ID = "bxgy"
MODULE = "bundles"
TITLE = "Buy-X-get-Y bundle offers"

_CATEGORIES = ["grocery", "electronics", "clothing", "books", "home"]


def draw_params(rng):
    buy_x = rng.choice([2, 3])
    return {
        "category": rng.choice(_CATEGORIES),
        "buy_x": buy_x,
        "get_y": rng.choice([1, 2]) if buy_x == 3 else 1,
    }


def requirements(p):
    return [
        "The module `cartsathi/bundles.py` provides `bundle_discount_cents(cart)` "
        "and `bundle_total_cents(cart)`.",
        "The offer applies to `%s` items only: for every complete group of "
        "%d units (buy %d, get %d free), the %d cheapest units in the group "
        "count are free."
        % (p["category"], p["buy_x"] + p["get_y"], p["buy_x"], p["get_y"],
           p["get_y"]),
        "Free units are always the cheapest eligible units in the cart.",
        "Units left over after complete groups are paid in full. Items in "
        "other categories never count toward a group and are never free.",
        "`bundle_discount_cents` returns the total price of the free units.",
        "`bundle_total_cents` returns subtotal - bundle discount + shipping, "
        "where shipping follows the repo's base rule applied to the "
        "discounted subtotal (free when that amount is 0 or at least 10000 "
        "cents, otherwise 499 cents).",
    ]


def render_impl(p):
    return '''"""Buy-X-get-Y bundles (ForgeBench reference implementation)."""
from cartsathi.cart import FLAT_SHIPPING_CENTS, FREE_SHIPPING_THRESHOLD_CENTS

CATEGORY = %(cat)r
BUY_X = %(x)d
GET_Y = %(y)d


def _shipping_on(amount_cents):
    if amount_cents == 0 or amount_cents >= FREE_SHIPPING_THRESHOLD_CENTS:
        return 0
    return FLAT_SHIPPING_CENTS


def bundle_discount_cents(cart):
    prices = []
    for it in cart.items():
        if it.category == CATEGORY:  # M:category
            prices.extend([it.unit_price_cents] * it.qty)
    prices.sort()
    groups = len(prices) // (BUY_X + GET_Y)  # M:group
    free_units = groups * GET_Y
    return sum(prices[:free_units])  # M:cheapest


def bundle_total_cents(cart):
    discount = bundle_discount_cents(cart)
    rest = cart.subtotal_cents() - discount
    return rest + _shipping_on(rest)
''' % {"cat": p["category"], "x": p["buy_x"], "y": p["get_y"]}


def _discount(prices, buy_x, get_y):
    prices = sorted(prices)
    groups = len(prices) // (buy_x + get_y)
    return sum(prices[: groups * get_y])


def render_tests(p):
    cat = p["category"]
    x, y = p["buy_x"], p["get_y"]
    group = x + y
    other = next(c for c in _CATEGORIES if c != cat)
    # One full group with distinct prices: cheapest y are free.
    prices1 = [100 * (i + 1) for i in range(group)]  # 100,200,...
    disc1 = _discount(prices1, x, y)
    rows1 = ", ".join('("S%d", %d, 1, %r)' % (i, pr, cat)
                      for i, pr in enumerate(prices1))
    # One unit short of a group: nothing free.
    short_prices = [500] * (group - 1)
    # Two full groups of equal price.
    two_price = 400
    two_disc = _discount([two_price] * (2 * group), x, y)
    # Total case: one group, discount pulls subtotal under the free-shipping line.
    big = 3000
    big_disc = _discount([big] * group, x, y)
    big_rest = big * group - big_disc
    big_total = big_rest + shipping_on(big_rest)
    return TEST_PREAMBLE + '''from cartsathi.bundles import bundle_discount_cents, bundle_total_cents


class TestBundles(unittest.TestCase):
    def test_full_group_cheapest_free(self):
        cart = make_cart(%(rows1)s)
        self.assertEqual(bundle_discount_cents(cart), %(disc1)d)

    def test_one_short_of_group_nothing_free(self):
        cart = make_cart(("A", 500, %(short)d, %(cat)r))
        self.assertEqual(bundle_discount_cents(cart), 0)

    def test_two_groups(self):
        cart = make_cart(("A", %(two_price)d, %(two_units)d, %(cat)r))
        self.assertEqual(bundle_discount_cents(cart), %(two_disc)d)

    def test_other_category_never_counts(self):
        cart = make_cart(("A", 500, %(group)d, %(other)r))
        self.assertEqual(bundle_discount_cents(cart), 0)

    def test_leftover_units_paid_in_full(self):
        cart = make_cart(("A", 200, %(group_plus)d, %(cat)r))
        self.assertEqual(bundle_discount_cents(cart), %(leftover_disc)d)

    def test_total_uses_discounted_subtotal_for_shipping(self):
        cart = make_cart(("A", %(big)d, %(group)d, %(cat)r))
        self.assertEqual(bundle_total_cents(cart), %(big_total)d)


if __name__ == "__main__":
    unittest.main()
''' % {
        "rows1": rows1, "disc1": disc1, "short": group - 1, "cat": cat,
        "two_price": two_price, "two_units": 2 * group, "two_disc": two_disc,
        "other": other, "group": group, "group_plus": group + 1,
        "leftover_disc": _discount([200] * (group + 1), x, y),
        "big": big, "big_total": big_total,
    }


def mutant_defs(p):
    other = next(c for c in _CATEGORIES if c != p["category"])
    return [
        {"name": "group_size_off_by_one", "marker": "# M:group",
         "old": "len(prices) // (BUY_X + GET_Y)", "new": "len(prices) // BUY_X",
         "rule": "a group is buy-X plus get-Y units, not buy-X alone"},
        {"name": "most_expensive_free", "marker": "# M:cheapest",
         "old": "sum(prices[:free_units])",
         "new": "sum(prices[len(prices) - free_units:]) if free_units else 0",
         "rule": "the cheapest units are the free ones"},
        {"name": "offer_on_wrong_category", "marker": "# M:category",
         "old": "it.category == CATEGORY", "new": "it.category == %r" % other,
         "rule": "the offer applies to the named category only"},
    ]
