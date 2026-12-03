"""Buy-X-get-Y bundles (ForgeBench reference implementation)."""
from cartsathi.cart import FLAT_SHIPPING_CENTS, FREE_SHIPPING_THRESHOLD_CENTS

CATEGORY = 'electronics'
BUY_X = 2
GET_Y = 1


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
