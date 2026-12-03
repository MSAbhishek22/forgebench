"""Feature families registry.

Each family module exposes: FAMILY_ID, MODULE, TITLE, draw_params,
requirements, render_impl, render_tests, mutant_defs.
"""
from . import bundles, discount, loyalty, reservations, shipping, taxes

FAMILIES = {
    bundles.FAMILY_ID: bundles,
    discount.FAMILY_ID: discount,
    loyalty.FAMILY_ID: loyalty,
    reservations.FAMILY_ID: reservations,
    shipping.FAMILY_ID: shipping,
    taxes.FAMILY_ID: taxes,
}


def get_family(family_id):
    if family_id not in FAMILIES:
        raise KeyError("unknown family %r (have: %s)"
                       % (family_id, ", ".join(sorted(FAMILIES))))
    return FAMILIES[family_id]
