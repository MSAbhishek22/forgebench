"""Cart reservations (ForgeBench reference implementation)."""

TTL_SECONDS = 1800


class ReservationExpired(Exception):
    """Raised when checking out with an expired reservation."""


class Reservation:
    def __init__(self, cart, created_ts):
        self.cart = cart
        self.created_ts = created_ts
        self.expires_ts = created_ts + TTL_SECONDS  # M:ttl


def reserve(cart, now_ts):
    return Reservation(cart, now_ts)


def is_active(reservation, now_ts):
    return now_ts < reservation.expires_ts  # M:boundary


def checkout_total_cents(reservation, now_ts):
    if not is_active(reservation, now_ts):
        raise ReservationExpired("reservation expired")  # M:raise
    return reservation.cart.total_cents()
