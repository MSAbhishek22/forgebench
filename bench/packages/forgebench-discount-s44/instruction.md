# Discount codes with threshold, eligibility and cap

You are working in **CartSathi-core**, a small Python shopping-cart library
(starting commit `13951fe3275650103e75c29f0a2485676b94a0c7`). The library has no feature described
below yet. Implement it exactly as specified.

## Requirements

- The module `cartsathi/discounts.py` provides `discount_cents(cart, code)` and `discounted_total_cents(cart, code)`.
- There is exactly one valid code: `DEAL25`. Any other code raises `ValueError`.
- The code gives 25% off, but only when the cart subtotal is at least 8000 cents. Below that, the discount is 0.
- The percentage applies only to the subtotal of items in these categories: electronics, grocery. Items in other categories get no discount.
- The discount is rounded half-up to whole cents: (eligible * percent + 50) // 100.
- The discount never exceeds 2500 cents, however large the cart is.
- `discounted_total_cents` returns subtotal - discount + shipping, where shipping follows the repo's base rule applied to the discounted subtotal (free when that amount is 0 or at least 10000 cents, otherwise 499 cents).

## Rules

- Add the new module named above; do not change the public behaviour
  of the existing code. The repo's existing test suite
  (`tests/test_cart.py`) must keep passing unchanged.
- Money is always integer cents. Do not use floats for money.
- Standard library only; no new dependencies.
- Hidden tests will verify the feature behaviour described above,
  including the boundary cases (exactly at a threshold, exactly at a
  cap, exactly at an expiry).
