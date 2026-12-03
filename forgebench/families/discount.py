"""Family: discount codes with a spending threshold, category
eligibility and a discount cap.

Public API (module cartsathi/discounts.py):
    discount_cents(cart, code) -> int
    discounted_total_cents(cart, code) -> int
"""
from .common import TEST_PREAMBLE, find_price, half_up_percent, shipping_on

FAMILY_ID = "discount"
MODULE = "discounts"
TITLE = "Discount codes with threshold, eligibility and cap"

_CODE_STEMS = ["SAVER", "FEST", "MEGA", "BULK", "DEAL"]
_CATEGORY_POOL = ["grocery", "electronics", "clothing", "books", "home"]


def draw_params(rng):
    percent = rng.choice([10, 15, 20, 25])
    stem = rng.choice(_CODE_STEMS)
    threshold = rng.choice([2000, 5000, 8000])
    if rng.random() < 0.5:
        eligible = None
    else:
        eligible = sorted(rng.sample(_CATEGORY_POOL, 2))
    # The cap must exceed the discount at the threshold basket, otherwise
    # the cap would mask the percent and rounding rules completely and no
    # test could observe them (a spec-design constraint, stated openly).
    min_cap = (threshold * percent) // 100 + 250
    cap_choices = [c for c in (500, 1000, 1500, 2500) if c >= min_cap]
    return {
        "code": "%s%d" % (stem, percent),
        "percent": percent,
        "min_subtotal_cents": threshold,
        "eligible_categories": eligible,
        "max_discount_cents": rng.choice(cap_choices or [2500]),
    }


def requirements(p):
    lines = [
        "The module `cartsathi/discounts.py` provides `discount_cents(cart, code)` "
        "and `discounted_total_cents(cart, code)`.",
        "There is exactly one valid code: `%s`. Any other code raises `ValueError`."
        % p["code"],
        "The code gives %d%% off, but only when the cart subtotal is at least "
        "%d cents. Below that, the discount is 0." % (p["percent"], p["min_subtotal_cents"]),
    ]
    if p["eligible_categories"] is None:
        lines.append("The percentage applies to the whole subtotal.")
    else:
        lines.append(
            "The percentage applies only to the subtotal of items in these "
            "categories: %s. Items in other categories get no discount."
            % ", ".join(p["eligible_categories"]))
    lines += [
        "The discount is rounded half-up to whole cents: "
        "(eligible * percent + 50) // 100.",
        "The discount never exceeds %d cents, however large the cart is."
        % p["max_discount_cents"],
        "`discounted_total_cents` returns subtotal - discount + shipping, where "
        "shipping follows the repo's base rule applied to the discounted "
        "subtotal (free when that amount is 0 or at least 10000 cents, "
        "otherwise 499 cents).",
    ]
    return lines


def render_impl(p):
    if p["eligible_categories"] is None:
        eligible_repr = "None"
    else:
        eligible_repr = "frozenset(%r)" % (sorted(p["eligible_categories"]),)
    return '''"""Discount codes for CartSathi-core (ForgeBench reference implementation)."""
from cartsathi.cart import FLAT_SHIPPING_CENTS, FREE_SHIPPING_THRESHOLD_CENTS

CODE = %(code)r
PERCENT = %(percent)d
MIN_SUBTOTAL_CENTS = %(min)d
ELIGIBLE_CATEGORIES = %(eligible)s
MAX_DISCOUNT_CENTS = %(cap)d


def _shipping_on(amount_cents):
    if amount_cents == 0 or amount_cents >= FREE_SHIPPING_THRESHOLD_CENTS:
        return 0
    return FLAT_SHIPPING_CENTS


def discount_cents(cart, code):
    if code != CODE:
        raise ValueError("unknown discount code: %%r" %% (code,))
    subtotal = cart.subtotal_cents()
    if subtotal < MIN_SUBTOTAL_CENTS:  # M:threshold
        return 0
    if ELIGIBLE_CATEGORIES is None:
        eligible = subtotal
    else:
        eligible = sum(it.line_total_cents() for it in cart.items() if it.category in ELIGIBLE_CATEGORIES)  # M:eligibility
    raw = (eligible * PERCENT + 50) // 100  # M:round
    return min(raw, MAX_DISCOUNT_CENTS)  # M:cap


def discounted_total_cents(cart, code):
    discount = discount_cents(cart, code)
    rest = cart.subtotal_cents() - discount
    return rest + _shipping_on(rest)
''' % {"code": p["code"], "percent": p["percent"], "min": p["min_subtotal_cents"],
       "eligible": eligible_repr, "cap": p["max_discount_cents"]}


def render_tests(p):
    code = p["code"]
    pct = p["percent"]
    threshold = p["min_subtotal_cents"]
    cap = p["max_discount_cents"]
    eligible = p["eligible_categories"]
    # Category used by the single-item tests: must itself be discountable.
    test_cat = eligible[0] if eligible else "grocery"

    # A price at/above threshold whose percent needs half-up rounding and
    # stays under the cap.
    round_price = find_price(
        lambda v: v >= threshold
        and (v * pct) % 100 >= 50
        and half_up_percent(v, pct) < cap
        and half_up_percent(v, pct) != (v * pct) // 100,
        threshold)
    round_discount = half_up_percent(round_price, pct)

    # A price so large the cap binds.
    cap_price = find_price(
        lambda v: half_up_percent(v, pct) > cap, threshold)

    if eligible is None:
        elig_block = ""
    else:
        in_cat, out_cat = eligible[0], next(
            c for c in _CATEGORY_POOL if c not in eligible)
        # Mixed cart: both parts above nothing; eligible part alone priced
        # so its discount is exact and under the cap.
        in_price = find_price(
            lambda v: v + 3000 >= threshold
            and half_up_percent(v, pct) < cap, 1000)
        elig_discount = half_up_percent(in_price, pct)
        elig_block = '''
    def test_only_eligible_categories_discounted(self):
        cart = make_cart(("IN", %(in_price)d, 1, %(in_cat)r),
                         ("OUT", 3000, 1, %(out_cat)r))
        self.assertEqual(discount_cents(cart, CODE), %(elig_discount)d)

    def test_ineligible_only_cart_gets_no_discount(self):
        cart = make_cart(("OUT", %(thresh)d, 1, %(out_cat)r))
        self.assertEqual(discount_cents(cart, CODE), 0)
''' % {"in_price": in_price, "in_cat": in_cat, "out_cat": out_cat,
       "elig_discount": elig_discount, "thresh": threshold}

    # Shipping interaction: discount pulls the subtotal under 10000.
    # (Uses the effective discount — percent result limited by the cap.)
    def _eff(v):
        return min(half_up_percent(v, pct), cap)
    ship_price = find_price(
        lambda v: v >= 10000 and v - _eff(v) < 10000,
        max(threshold, 10000))
    ship_discount = _eff(ship_price)
    ship_total = ship_price - ship_discount + shipping_on(ship_price - ship_discount)

    return TEST_PREAMBLE + '''from cartsathi.discounts import discount_cents, discounted_total_cents

CODE = %(code)r


class TestDiscount(unittest.TestCase):
    def test_unknown_code_raises(self):
        cart = make_cart(("A", %(thresh)d, 1, "grocery"))
        with self.assertRaises(ValueError):
            discount_cents(cart, "NOPE")

    def test_below_threshold_no_discount(self):
        cart = make_cart(("A", %(below)d, 1, "grocery"))
        self.assertEqual(discount_cents(cart, CODE), 0)
        self.assertEqual(discounted_total_cents(cart, CODE), %(below_total)d)

    def test_at_threshold_discount_applies(self):
        cart = make_cart(("A", %(thresh)d, 1, %(test_cat)r))
        self.assertEqual(discount_cents(cart, CODE), %(thresh_discount)d)

    def test_percent_rounds_half_up(self):
        cart = make_cart(("A", %(round_price)d, 1, %(test_cat)r))
        self.assertEqual(discount_cents(cart, CODE), %(round_discount)d)

    def test_discount_is_capped(self):
        cart = make_cart(("A", %(cap_price)d, 1, %(test_cat)r))
        self.assertEqual(discount_cents(cart, CODE), %(cap)d)
%(elig_block)s
    def test_shipping_charged_on_discounted_subtotal(self):
        cart = make_cart(("A", %(ship_price)d, 1, %(test_cat)r))
        self.assertEqual(discounted_total_cents(cart, CODE), %(ship_total)d)


if __name__ == "__main__":
    unittest.main()
''' % {
        "code": code, "thresh": threshold, "below": threshold - 1,
        "below_total": (threshold - 1) + shipping_on(threshold - 1),
        "thresh_discount": min(half_up_percent(threshold, pct), cap),
        "round_price": round_price, "round_discount": round_discount,
        "cap_price": cap_price, "cap": cap, "elig_block": elig_block,
        "ship_price": ship_price, "ship_total": ship_total,
        "test_cat": test_cat,
    }


def mutant_defs(p):
    mutants = [
        {"name": "threshold_off_by_one", "marker": "# M:threshold",
         "old": "subtotal < MIN_SUBTOTAL_CENTS",
         "new": "subtotal <= MIN_SUBTOTAL_CENTS",
         "rule": "code applies at exactly the minimum subtotal"},
        {"name": "rounding_flipped_to_floor", "marker": "# M:round",
         "old": "(eligible * PERCENT + 50) // 100",
         "new": "(eligible * PERCENT) // 100",
         "rule": "discount rounds half-up, not down"},
        {"name": "cap_removed", "marker": "# M:cap",
         "old": "min(raw, MAX_DISCOUNT_CENTS)", "new": "raw",
         "rule": "discount never exceeds the cap"},
    ]
    if p["eligible_categories"] is not None:
        mutants.append(
            {"name": "eligibility_dropped", "marker": "# M:eligibility",
             "old": "eligible = sum(it.line_total_cents() for it in cart.items() "
                    "if it.category in ELIGIBLE_CATEGORIES)",
             "new": "eligible = subtotal",
             "rule": "only eligible categories are discounted"})
    return mutants
