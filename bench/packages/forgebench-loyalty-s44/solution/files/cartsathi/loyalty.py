"""Loyalty points (ForgeBench reference implementation)."""
from cartsathi.cart import FLAT_SHIPPING_CENTS, FREE_SHIPPING_THRESHOLD_CENTS

EARN_BLOCK_CENTS = 1000
POINT_VALUE_CENTS = 25
MAX_REDEEM_PERCENT = 20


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
