"""Shared snippets for family modules.

The shipping convention used by every money-changing feature (stated
in each generated spec): after a discount, shipping is the repo's base
rule applied to the discounted subtotal — free when the amount is 0 or
at least 10000 cents, otherwise a flat 499 cents.
"""

SHIPPING_HELPER = '''
def _shipping_on(amount_cents):
    if amount_cents == 0 or amount_cents >= FREE_SHIPPING_THRESHOLD_CENTS:
        return 0
    return FLAT_SHIPPING_CENTS
'''

TEST_PREAMBLE = '''import unittest

from cartsathi.cart import Cart


def make_cart(*rows):
    c = Cart()
    for sku, price, qty, cat in rows:
        c.add_item(sku, sku, price, qty, cat)
    return c

'''


def shipping_on(amount_cents):
    """Generator-side copy of the shipping convention, used to compute
    expected values in generated tests. Written from the spec text,
    independently of any family's implementation template."""
    if amount_cents == 0 or amount_cents >= 10000:
        return 0
    return 499


def half_up_percent(amount_cents, percent):
    return (amount_cents * percent + 50) // 100


def find_price(predicate, start, step=1, limit=100000):
    """Deterministic search for a price satisfying a predicate."""
    price = start
    for _ in range(limit):
        if predicate(price):
            return price
        price += step
    raise ValueError("no price found from %d" % start)
