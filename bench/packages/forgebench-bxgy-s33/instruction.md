# Buy-X-get-Y bundle offers

You are working in **CartSathi-core**, a small Python shopping-cart library
(starting commit `13951fe3275650103e75c29f0a2485676b94a0c7`). The library has no feature described
below yet. Implement it exactly as specified.

## Requirements

- The module `cartsathi/bundles.py` provides `bundle_discount_cents(cart)` and `bundle_total_cents(cart)`.
- The offer applies to `electronics` items only: for every complete group of 3 units (buy 2, get 1 free), the 1 cheapest units in the group count are free.
- Free units are always the cheapest eligible units in the cart.
- Units left over after complete groups are paid in full. Items in other categories never count toward a group and are never free.
- `bundle_discount_cents` returns the total price of the free units.
- `bundle_total_cents` returns subtotal - bundle discount + shipping, where shipping follows the repo's base rule applied to the discounted subtotal (free when that amount is 0 or at least 10000 cents, otherwise 499 cents).

## Rules

- Add the new module named above; do not change the public behaviour
  of the existing code. The repo's existing test suite
  (`tests/test_cart.py`) must keep passing unchanged.
- Money is always integer cents. Do not use floats for money.
- Standard library only; no new dependencies.
- Hidden tests will verify the feature behaviour described above,
  including the boundary cases (exactly at a threshold, exactly at a
  cap, exactly at an expiry).
