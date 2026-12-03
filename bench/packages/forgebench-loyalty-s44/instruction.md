# Loyalty points with earn blocks and a redemption cap

You are working in **CartSathi-core**, a small Python shopping-cart library
(starting commit `13951fe3275650103e75c29f0a2485676b94a0c7`). The library has no feature described
below yet. Implement it exactly as specified.

## Requirements

- The module `cartsathi/loyalty.py` provides `earn_points(cart)`, `redeem_discount_cents(cart, points_balance, points_to_redeem)` and `redeem_total_cents(cart, points_balance, points_to_redeem)`.
- Earning: a cart earns 1 point per complete 1000 cents of its subtotal (shipping is not counted). A part-block earns nothing.
- Redeeming: each point is worth 25 cents.
- The redemption discount is capped at 20% of the cart subtotal.
- Redeeming more points than the balance, or a negative number of points, raises `ValueError`.
- `redeem_total_cents` returns subtotal - redemption discount + shipping, where shipping follows the repo's base rule applied to the discounted subtotal (free when that amount is 0 or at least 10000 cents, otherwise 499 cents).

## Rules

- Add the new module named above; do not change the public behaviour
  of the existing code. The repo's existing test suite
  (`tests/test_cart.py`) must keep passing unchanged.
- Money is always integer cents. Do not use floats for money.
- Standard library only; no new dependencies.
- Hidden tests will verify the feature behaviour described above,
  including the boundary cases (exactly at a threshold, exactly at a
  cap, exactly at an expiry).
