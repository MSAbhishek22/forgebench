"""Family: tax by category, with a default rate and per-line rounding.

Public API (module cartsathi/taxes.py):
    tax_cents(cart) -> int
    taxed_total_cents(cart) -> int
"""
from .common import TEST_PREAMBLE, find_price

FAMILY_ID = "tax"
MODULE = "taxes"
TITLE = "Category tax rates with a default rate"

_CATEGORIES = ["grocery", "electronics", "clothing", "books", "home"]
_RATE_POOL = [0, 500, 1200, 1800, 2800]


def draw_params(rng):
    cats = rng.sample(_CATEGORIES, 3)
    rates = {}
    for cat in cats:
        rates[cat] = rng.choice([r for r in _RATE_POOL])
    default = rng.choice([500, 1200])
    return {"rates_bp": rates, "default_bp": default}


def requirements(p):
    rate_lines = ", ".join(
        "%s at %d.%02d%%" % (cat, bp // 100, bp % 100)
        for cat, bp in sorted(p["rates_bp"].items()))
    return [
        "The module `cartsathi/taxes.py` provides `tax_cents(cart)` and "
        "`taxed_total_cents(cart)`.",
        "Tax rates by category: %s." % rate_lines,
        "Any category not listed above is taxed at the default rate of "
        "%d.%02d%%." % (p["default_bp"] // 100, p["default_bp"] % 100),
        "Tax is computed per cart line (unit price x qty) and rounded "
        "half-up to whole cents per line: (line_total * rate_bp + 5000) "
        "// 10000. Line taxes are then summed.",
        "`taxed_total_cents` returns subtotal + tax + shipping, where "
        "shipping is the repo's base rule on the pre-tax subtotal.",
    ]


def render_impl(p):
    rates_repr = repr({k: p["rates_bp"][k] for k in sorted(p["rates_bp"])})
    return '''"""Category taxes (ForgeBench reference implementation)."""

RATES_BP = %(rates)s  # M:rates
DEFAULT_BP = %(default)d


def tax_cents(cart):
    total = 0
    for it in cart.items():
        rate = RATES_BP.get(it.category, DEFAULT_BP)  # M:default
        total += (it.line_total_cents() * rate + 5000) // 10000  # M:round
    return total


def taxed_total_cents(cart):
    return cart.subtotal_cents() + tax_cents(cart) + cart.shipping_cents()
''' % {"rates": rates_repr, "default": p["default_bp"]}


def _line_tax(line_total, bp):
    return (line_total * bp + 5000) // 10000


def render_tests(p):
    rates = p["rates_bp"]
    default = p["default_bp"]
    rated = sorted(rates)
    unrated = next(c for c in _CATEGORIES if c not in rates)
    first = rated[0]
    # Rounding test needs a (category, rate) pair with rate > 0: prefer a
    # rated category, else the unrated category at the default rate.
    round_cat, round_rate = None, 0
    for cat in rated:
        if rates[cat] > 0:
            round_cat, round_rate = cat, rates[cat]
            break
    if round_cat is None:
        round_cat, round_rate = unrated, default
    round_price = find_price(
        lambda v: (v * round_rate) % 10000 >= 5000
        and _line_tax(v, round_rate) != (v * round_rate) // 10000,
        101)
    round_block = '''
    def test_tax_rounds_half_up_per_line(self):
        cart = make_cart(("A", %(rp)d, 1, %(rcat)r))
        self.assertEqual(tax_cents(cart), %(rt)d)
''' % {"rp": round_price, "rcat": round_cat,
       "rt": _line_tax(round_price, round_rate)}

    multi_rows = ", ".join(
        '("S%d", 1000, 1, %r)' % (i, cat) for i, cat in enumerate(rated))
    multi_tax = sum(_line_tax(1000, rates[cat]) for cat in rated)
    return TEST_PREAMBLE + '''from cartsathi.taxes import tax_cents, taxed_total_cents


class TestTaxes(unittest.TestCase):
    def test_rated_category(self):
        cart = make_cart(("A", 10000, 1, %(first)r))
        self.assertEqual(tax_cents(cart), %(first_tax)d)

    def test_unrated_category_uses_default(self):
        cart = make_cart(("A", 10000, 1, %(unrated)r))
        self.assertEqual(tax_cents(cart), %(default_tax)d)

    def test_qty_multiplies_line_before_tax(self):
        cart = make_cart(("A", 1000, 3, %(first)r))
        self.assertEqual(tax_cents(cart), %(qty_tax)d)
%(round_block)s
    def test_multi_category_sum(self):
        cart = make_cart(%(multi_rows)s)
        self.assertEqual(tax_cents(cart), %(multi_tax)d)

    def test_total_is_subtotal_plus_tax_plus_base_shipping(self):
        cart = make_cart(("A", 5000, 1, %(first)r))
        self.assertEqual(taxed_total_cents(cart), %(total_case)d)


if __name__ == "__main__":
    unittest.main()
''' % {
        "first": first, "first_tax": _line_tax(10000, rates[first]),
        "unrated": unrated, "default_tax": _line_tax(10000, default),
        "qty_tax": _line_tax(3000, rates[first]),
        "round_block": round_block,
        "multi_rows": multi_rows, "multi_tax": multi_tax,
        "total_case": 5000 + _line_tax(5000, rates[first]) + 499,
    }


def mutant_defs(p):
    rates = p["rates_bp"]
    rated = sorted(rates)
    # Swap the first rated category's rate with a different value.
    first = rated[0]
    other_rate = next(r for r in _RATE_POOL if r != rates[first])
    return [
        {"name": "default_rate_ignored", "marker": "# M:default",
         "old": "RATES_BP.get(it.category, DEFAULT_BP)",
         "new": "RATES_BP.get(it.category, 0)",
         "rule": "unlisted categories use the default rate"},
        {"name": "rounding_flipped_to_floor", "marker": "# M:round",
         "old": "(it.line_total_cents() * rate + 5000) // 10000",
         "new": "(it.line_total_cents() * rate) // 10000",
         "rule": "line tax rounds half-up, not down"},
        {"name": "category_rate_wrong", "marker": "# M:rates",
         "old": "%r: %d" % (first, rates[first]),
         "new": "%r: %d" % (first, other_rate),
         "rule": "each category is taxed at its own rate"},
    ]
