# Cart reservations with an expiry timer

You are working in **CartSathi-core**, a small Python shopping-cart library
(starting commit `13951fe3275650103e75c29f0a2485676b94a0c7`). The library has no feature described
below yet. Implement it exactly as specified.

## Requirements

- The module `cartsathi/reservations.py` provides `reserve(cart, now_ts)`, `is_active(reservation, now_ts)`, `checkout_total_cents(reservation, now_ts)` and the exception `ReservationExpired`.
- A reservation holds its cart for exactly 1800 seconds from the moment it is created: `reservation.expires_ts == created + 1800`.
- The reservation is active strictly before `expires_ts`. At exactly `expires_ts` it is already expired.
- `checkout_total_cents` returns the cart's total (the repo's base total: subtotal + base shipping) while the reservation is active.
- Calling `checkout_total_cents` at or after `expires_ts` raises `ReservationExpired`.
- All times are integer epoch seconds passed in by the caller; the module never reads the wall clock.

## Rules

- Add the new module named above; do not change the public behaviour
  of the existing code. The repo's existing test suite
  (`tests/test_cart.py`) must keep passing unchanged.
- Money is always integer cents. Do not use floats for money.
- Standard library only; no new dependencies.
- Hidden tests will verify the feature behaviour described above,
  including the boundary cases (exactly at a threshold, exactly at a
  cap, exactly at an expiry).
