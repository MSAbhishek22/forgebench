# CartSathi-core

A small, working shopping-cart library in Python (stdlib only). It is the
demonstration input repository for the ForgeBench task factory: ForgeBench
reads this repo and generates feature-development task packages against it.

## Layout

- `cartsathi/cart.py` — `Cart` and `Item`. Money is integer cents.
- `tests/test_cart.py` — the repo's own test suite.

## Base behaviour

- Items are keyed by SKU; adding the same SKU again merges quantities
  (a conflicting price or category for the same SKU is rejected).
- Categories: grocery, electronics, clothing, books, home.
- Subtotal is the sum of `unit_price_cents * qty` over all items.
- Shipping: free when the subtotal is 0 or at least 10000 cents,
  otherwise a flat 499 cents.
- Total = subtotal + shipping.

## Run the tests

```
python -m unittest discover -s tests -t .
```
