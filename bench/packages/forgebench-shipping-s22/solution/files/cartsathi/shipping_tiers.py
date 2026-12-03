"""Spend-tier shipping (ForgeBench reference implementation)."""

BANDS = ((0, 599), (3000, 399), (10000, 0))
OVERSIZE_CATEGORY = 'electronics'
OVERSIZE_PER_UNIT_CENTS = 200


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
