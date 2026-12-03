"""Family: spend-tier shipping with an oversize-item surcharge.

Public API (module cartsathi/shipping_tiers.py):
    tiered_shipping_cents(cart) -> int
    tiered_total_cents(cart) -> int
"""
from .common import TEST_PREAMBLE

FAMILY_ID = "shipping"
MODULE = "shipping_tiers"
TITLE = "Spend-tier shipping with oversize surcharge"

_CATEGORIES = ["grocery", "electronics", "clothing", "books", "home"]


def draw_params(rng):
    mid = rng.choice([3000, 5000])
    top = rng.choice([10000, 15000])
    return {
        "bands": [[0, rng.choice([599, 699])],
                  [mid, rng.choice([299, 399])],
                  [top, 0]],
        "oversize_category": rng.choice(_CATEGORIES),
        "oversize_per_unit_cents": rng.choice([100, 150, 200]),
    }


def requirements(p):
    bands = p["bands"]
    lines = [
        "The module `cartsathi/shipping_tiers.py` provides "
        "`tiered_shipping_cents(cart)` and `tiered_total_cents(cart)`. "
        "These replace the repo's base shipping rule for carts that use them.",
        "An empty cart ships for 0.",
        "Otherwise the base fee depends on the subtotal band: below %d cents "
        "the fee is %d cents; from %d up to %d cents the fee is %d cents; "
        "from %d cents up the fee is %d cents."
        % (bands[1][0], bands[0][1], bands[1][0], bands[2][0], bands[1][1],
           bands[2][0], bands[2][1]),
        "On top of the base fee, every unit of a `%s` item adds a %d-cent "
        "oversize surcharge." % (p["oversize_category"],
                                 p["oversize_per_unit_cents"]),
        "`tiered_total_cents` returns subtotal + tiered shipping.",
    ]
    return lines


def render_impl(p):
    bands_repr = repr(tuple((int(b[0]), int(b[1])) for b in p["bands"]))
    return '''"""Spend-tier shipping (ForgeBench reference implementation)."""

BANDS = %(bands)s
OVERSIZE_CATEGORY = %(cat)r
OVERSIZE_PER_UNIT_CENTS = %(per)d


def tiered_shipping_cents(cart):
    subtotal = cart.subtotal_cents()
    if subtotal == 0:
        return 0
    fee = BANDS[0][1]
    for minimum, band_fee in BANDS:
        if subtotal >= minimum:  # M:threshold
            fee = band_fee
    oversize_units = sum(it.qty for it in cart.items() if it.category == OVERSIZE_CATEGORY)  # M:category
    return fee + oversize_units * OVERSIZE_PER_UNIT_CENTS  # M:surcharge


def tiered_total_cents(cart):
    return cart.subtotal_cents() + tiered_shipping_cents(cart)
''' % {"bands": bands_repr, "cat": p["oversize_category"],
       "per": p["oversize_per_unit_cents"]}


def _fee_for(bands, subtotal):
    if subtotal == 0:
        return 0
    fee = bands[0][1]
    for minimum, band_fee in bands:
        if subtotal >= minimum:
            fee = band_fee
    return fee


def render_tests(p):
    bands = [tuple(b) for b in p["bands"]]
    cat = p["oversize_category"]
    per = p["oversize_per_unit_cents"]
    other = next(c for c in _CATEGORIES if c != cat)
    mid, top = bands[1][0], bands[2][0]
    return TEST_PREAMBLE + '''from cartsathi.shipping_tiers import tiered_shipping_cents, tiered_total_cents


class TestTieredShipping(unittest.TestCase):
    def test_empty_cart_free(self):
        self.assertEqual(tiered_shipping_cents(make_cart()), 0)

    def test_lowest_band(self):
        cart = make_cart(("A", %(low_price)d, 1, %(other)r))
        self.assertEqual(tiered_shipping_cents(cart), %(low_fee)d)

    def test_just_below_mid_band(self):
        cart = make_cart(("A", %(mid_minus)d, 1, %(other)r))
        self.assertEqual(tiered_shipping_cents(cart), %(low_fee)d)

    def test_at_mid_band(self):
        cart = make_cart(("A", %(mid)d, 1, %(other)r))
        self.assertEqual(tiered_shipping_cents(cart), %(mid_fee)d)

    def test_just_below_top_band(self):
        cart = make_cart(("A", %(top_minus)d, 1, %(other)r))
        self.assertEqual(tiered_shipping_cents(cart), %(mid_fee)d)

    def test_at_top_band(self):
        cart = make_cart(("A", %(top)d, 1, %(other)r))
        self.assertEqual(tiered_shipping_cents(cart), %(top_fee)d)

    def test_oversize_surcharge_per_unit(self):
        cart = make_cart(("A", 1000, 3, %(cat)r))
        self.assertEqual(tiered_shipping_cents(cart), %(surcharge_total)d)

    def test_other_category_has_no_surcharge(self):
        cart = make_cart(("A", 1000, 3, %(other)r))
        self.assertEqual(tiered_shipping_cents(cart), %(plain_3000_fee)d)

    def test_total_is_subtotal_plus_shipping(self):
        cart = make_cart(("A", %(mid)d, 1, %(cat)r))
        self.assertEqual(tiered_total_cents(cart), %(total_case)d)


if __name__ == "__main__":
    unittest.main()
''' % {
        "low_price": mid - 1000, "low_fee": _fee_for(bands, mid - 1000),
        "mid_minus": mid - 1, "mid": mid, "mid_fee": _fee_for(bands, mid),
        "top_minus": top - 1, "top": top, "top_fee": _fee_for(bands, top),
        "cat": cat, "other": other,
        "surcharge_total": _fee_for(bands, 3000) + 3 * per,
        "plain_3000_fee": _fee_for(bands, 3000),
        "total_case": mid + _fee_for(bands, mid) + per,
    }


def mutant_defs(p):
    other = next(c for c in _CATEGORIES if c != p["oversize_category"])
    return [
        {"name": "band_threshold_off_by_one", "marker": "# M:threshold",
         "old": "if subtotal >= minimum:", "new": "if subtotal > minimum:",
         "rule": "a band starts at exactly its minimum subtotal"},
        {"name": "surcharge_dropped", "marker": "# M:surcharge",
         "old": "return fee + oversize_units * OVERSIZE_PER_UNIT_CENTS",
         "new": "return fee",
         "rule": "oversize units add a per-unit surcharge"},
        {"name": "surcharge_wrong_category", "marker": "# M:category",
         "old": "it.category == OVERSIZE_CATEGORY",
         "new": "it.category == %r" % other,
         "rule": "the surcharge applies to the named category only"},
    ]
