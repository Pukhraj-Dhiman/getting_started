"""Fetch offers from all sources and turn them into a recommendation."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field, replace

from .matching import filter_matching
from .models import Comparison, Offer, ProductDetails, Weights
from .scoring import explain, score_offers
from .sources import Source, store_key


@dataclass
class FetchResult:
    offers: list[Offer] = field(default_factory=list)
    errors: dict[str, str] = field(default_factory=dict)  # source name -> message


async def fetch_offers(query: str, sources: list[Source], timeout: float = 30.0) -> FetchResult:
    """Ask every source in parallel. One failing source does not hide the others' results."""
    results = await asyncio.gather(
        *(asyncio.wait_for(s.search(query), timeout) for s in sources), return_exceptions=True
    )
    fetched = FetchResult()
    for source, result in zip(sources, results, strict=True):
        if isinstance(result, asyncio.TimeoutError):
            fetched.errors[source.name] = f"No answer within {timeout:.0f} seconds."
        elif isinstance(result, Exception):
            fetched.errors[source.name] = str(result) or type(result).__name__
        else:
            fetched.offers.extend(result)
    return fetched


def compare(
    query: str, offers: list[Offer], weights: Weights, errors: dict[str, str] | None = None
) -> Comparison:
    """Filter to the searched product, keep each store's best listing, rank stores.

    This is pure and fast, so the UI calls it again whenever the buyer moves a
    priority slider, without fetching prices again.
    """
    matched, dropped = filter_matching(query, offers)

    # A store can list the product several times (different sellers); rank its best one and
    # keep the rest as "other sellers".
    best_per_store: dict[str, Offer] = {}
    others: dict[str, list[Offer]] = {}
    for scored in score_offers(matched, weights):
        best = best_per_store.setdefault(store_key(scored.offer.store), scored.offer)
        if best is not scored.offer:
            others.setdefault(best.store, []).append(scored.offer)

    ranked = score_offers(list(best_per_store.values()), weights)
    recommended = ranked[0] if ranked and ranked[0].offer.in_stock else None
    return Comparison(
        query=query,
        ranked=ranked,
        recommended=recommended,
        reasons=explain(ranked) if ranked else [],
        errors=dict(errors or {}),
        filtered_out=dropped,
        other_sellers=others,
    )


def merge_offers(offers: list[Offer], extra: tuple[Offer, ...]) -> list[Offer]:
    """Add the stores found with the product details to the ones found by the search.

    The same listing often shows up in both. It is recognised by platform and near-equal price,
    and then only enriched (direct link, shipping, MRP, coupon, ...), not listed twice.
    """
    merged = list(offers)
    for new in extra:
        for i, old in enumerate(merged):
            same_seller = not old.seller or not new.seller or old.seller.casefold() == new.seller.casefold()
            if (
                store_key(old.store) == store_key(new.store)
                and same_seller
                and abs(old.price - new.price) <= 0.01 * old.price
            ):
                merged[i] = replace(
                    old,
                    url=new.url or old.url,
                    shipping=new.shipping or old.shipping,
                    delivery_days=old.delivery_days if old.delivery_days is not None else new.delivery_days,
                    rating=old.rating if old.rating is not None else new.rating,
                    review_count=old.review_count or new.review_count,
                    seller=old.seller or new.seller,
                    mrp=old.mrp or new.mrp,
                    coupon=old.coupon or new.coupon,
                    perks=old.perks or new.perks,
                )
                break
        else:
            merged.append(new)
    return merged


async def fetch_details(
    query: str, comparison: Comparison, sources: list[Source], timeout: float = 30.0
) -> tuple[ProductDetails | None, str | None]:
    """Details of the compared product, from the first source that has them.

    Returns (details, error message). The recommended offer comes first, so the details
    describe the listing the buyer is told to buy.
    """
    offers = [s.offer for s in comparison.ranked]
    if not offers:
        return None, None
    error = None
    for source in sources:
        details = getattr(source, "details", None)
        if details is None:
            continue
        try:
            found = await asyncio.wait_for(details(query, offers), timeout)
        except asyncio.TimeoutError:
            error = f"{source.name}: no product details within {timeout:.0f} seconds."
        except Exception as e:  # noqa: BLE001 -- a details failure must never hide the prices
            error = f"{source.name}: {e or type(e).__name__}"
        else:
            if found is not None:
                return found, None
    return None, error
