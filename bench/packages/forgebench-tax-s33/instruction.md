# Category tax rates with a default rate

You are working in **CartSathi-core**, a small Python shopping-cart library
(starting commit `13951fe3275650103e75c29f0a2485676b94a0c7`). The library has no feature described
below yet. Implement it exactly as specified.

## Requirements

- The module `cartsathi/taxes.py` provides `tax_cents(cart)` and `taxed_total_cents(cart)`.
- Tax rates by category: clothing at 18.00%, electronics at 12.00%, home at 5.00%.
- Any category not listed above is taxed at the default rate of 5.00%.
- Tax is computed per cart line (unit price x qty) and rounded half-up to whole cents per line: (line_total * rate_bp + 5000) // 10000. Line taxes are then summed.
- `taxed_total_cents` returns subtotal + tax + shipping, where shipping is the repo's base rule on the pre-tax subtotal.

## Rules

- Add the new module named above; do not change the public behaviour
  of the existing code. The repo's existing test suite
  (`tests/test_cart.py`) must keep passing unchanged.
- Money is always integer cents. Do not use floats for money.
- Standard library only; no new dependencies.
- Hidden tests will verify the feature behaviour described above,
  including the boundary cases (exactly at a threshold, exactly at a
  cap, exactly at an expiry).
