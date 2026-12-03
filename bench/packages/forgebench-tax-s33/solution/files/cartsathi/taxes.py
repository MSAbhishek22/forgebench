"""Category taxes (ForgeBench reference implementation)."""

RATES_BP = {'clothing': 1800, 'electronics': 1200, 'home': 500}  # M:rates
DEFAULT_BP = 500


def tax_cents(cart):
    total = 0
    for it in cart.items():
        rate = RATES_BP.get(it.category, DEFAULT_BP)  # M:default
        total += (it.line_total_cents() * rate + 5000) // 10000  # M:round
    return total


def taxed_total_cents(cart):
    return cart.subtotal_cents() + tax_cents(cart) + cart.shipping_cents()
