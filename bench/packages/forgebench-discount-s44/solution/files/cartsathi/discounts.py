"""Discount codes for CartSathi-core (ForgeBench reference implementation)."""
from cartsathi.cart import FLAT_SHIPPING_CENTS, FREE_SHIPPING_THRESHOLD_CENTS

CODE = 'DEAL25'
PERCENT = 25
MIN_SUBTOTAL_CENTS = 8000
ELIGIBLE_CATEGORIES = frozenset(['electronics', 'grocery'])
MAX_DISCOUNT_CENTS = 2500


def _shipping_on(amount_cents):
    if amount_cents == 0 or amount_cents >= FREE_SHIPPING_THRESHOLD_CENTS:
        return 0
    return FLAT_SHIPPING_CENTS


def discount_cents(cart, code):
    if code != CODE:
        raise ValueError("unknown discount code: %r" % (code,))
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
