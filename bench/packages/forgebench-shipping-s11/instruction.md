# Spend-tier shipping with oversize surcharge

You are working in **CartSathi-core**, a small Python shopping-cart library
(starting commit `13951fe3275650103e75c29f0a2485676b94a0c7`). The library has no feature described
below yet. Implement it exactly as specified.

## Requirements

- The module `cartsathi/shipping_tiers.py` provides `tiered_shipping_cents(cart)` and `tiered_total_cents(cart)`. These replace the repo's base shipping rule for carts that use them.
- An empty cart ships for 0.
- Otherwise the base fee depends on the subtotal band: below 5000 cents the fee is 699 cents; from 5000 up to 15000 cents the fee is 299 cents; from 15000 cents up the fee is 0 cents.
- On top of the base fee, every unit of a `electronics` item adds a 200-cent oversize surcharge.
- `tiered_total_cents` returns subtotal + tiered shipping.

## Rules

- Add the new module named above; do not change the public behaviour
  of the existing code. The repo's existing test suite
  (`tests/test_cart.py`) must keep passing unchanged.
- Money is always integer cents. Do not use floats for money.
- Standard library only; no new dependencies.
- Hidden tests will verify the feature behaviour described above,
  including the boundary cases (exactly at a threshold, exactly at a
  cap, exactly at an expiry).
