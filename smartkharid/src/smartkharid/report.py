"""The comparison as a table (every platform side by side) and as text to share."""

from __future__ import annotations

from dataclasses import dataclass

from .formatting import format_count, format_money
from .models import Comparison, Offer, ScoredOffer
from .sources import usual_courier

UNKNOWN = "Not shown"


def courier_text(o: Offer) -> str:
    """Courier named by the source, else the one the platform usually uses, clearly marked."""
    if o.courier:
        return o.courier
    usual = usual_courier(o.store)
    return f"Usually {usual}" if usual else UNKNOWN


def delivery_text(o: Offer) -> str:
    if o.delivery_days is None:
        return UNKNOWN
    if o.delivery_days <= 0:
        return "Today"
    return "Tomorrow" if o.delivery_days == 1 else f"{o.delivery_days} days"


def _stars(rating: float | None) -> str:
    return UNKNOWN if rating is None else f"{rating:.1f} / 5"


@dataclass(frozen=True)
class Row:
    label: str
    cells: tuple[str, ...]  # one per store, in the order of the ranked offers
    best: frozenset[int] = frozenset()  # cells holding the best value of this row


def table_rows(ranked: list[ScoredOffer]) -> list[Row]:
    offers = [s.offer for s in ranked]

    def row(label, text, value=None, lower_is_better=False) -> Row:
        best = frozenset()
        if value is not None:
            known = {i: v for i, o in enumerate(offers) if o.in_stock and (v := value(o)) is not None}
            if len(set(known.values())) > 1:  # nothing to highlight when all are equal
                top = (min if lower_is_better else max)(known.values())
                best = frozenset(i for i, v in known.items() if v == top)
        return Row(label, tuple(text(o) for o in offers), best)

    return [
        row("Total price", lambda o: format_money(o.total_price, o.currency), lambda o: o.total_price, True),
        row("Shipping", lambda o: format_money(o.shipping, o.currency) if o.shipping else "Free / not shown"),
        row(
            "MRP",
            lambda o: (
                f"{format_money(o.mrp, o.currency)} ({o.discount_percent}% off)"
                if o.discount_percent
                else UNKNOWN
            ),
        ),
        row("Delivery time", delivery_text, lambda o: o.delivery_days, True),
        row("Delivery company", courier_text),
        row("Product rating", lambda o: _stars(o.rating), lambda o: o.rating),
        row("Reviews", lambda o: format_count(o.review_count) if o.review_count else "None yet"),
        row("Seller", lambda o: o.seller or UNKNOWN),
        row("Seller rating", lambda o: _stars(o.seller_rating), lambda o: o.seller_rating),
        row("Platform rating", lambda o: _stars(o.store_rating), lambda o: o.store_rating),
        row("Coupon / offer", lambda o: o.coupon or "None shown"),
        row("Returns, payment", lambda o: ", ".join(o.perks) or UNKNOWN),
        row("Stock", lambda o: "In stock" if o.in_stock else "Out of stock"),
    ]


def share_text(c: Comparison, sample: bool = False) -> str:
    """Plain-text summary for WhatsApp, SMS or email."""
    lines = [f"{c.query}: price comparison"]
    if sample:
        lines.append("(sample prices from demo mode, not real)")
    for i, s in enumerate(c.ranked, 1):
        o = s.offer
        facts = [format_money(o.total_price, o.currency)]
        if not o.in_stock:
            facts.append("out of stock")
        if o.delivery_days is not None:
            facts.append(f"delivery {delivery_text(o).lower()}")
        if o.rating is not None:
            facts.append(f"rated {o.rating:.1f}/5")
        if o.seller_rating is not None:
            facts.append(f"seller {o.seller_rating:.1f}/5")
        lines.append(f"{i}. {o.store}: " + ", ".join(facts))
    if c.recommended:
        lines.append(f"Best place to buy: {c.recommended.offer.store}")
        if c.recommended.offer.url:
            lines.append(c.recommended.offer.url)
    return "\n".join(lines)
