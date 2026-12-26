"""Products the buyer is waiting on: price history per product and an optional target price.

Everything is kept on the device. Prices are recorded whenever the product is compared or the
buyer taps "Check prices"; there is no server that could check them in the background.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field

from .formatting import format_money

MAX_HISTORY = 60  # one entry per day


@dataclass
class WatchItem:
    query: str
    source: str  # "demo" or "serpapi": sample and live prices must never share a history
    currency: str = "INR"
    target: float | None = None
    history: list[tuple[str, float, str]] = field(default_factory=list)  # (ISO date, price, store)

    @property
    def price(self) -> float | None:
        return self.history[-1][1] if self.history else None

    @property
    def store(self) -> str:
        return self.history[-1][2] if self.history else ""

    @property
    def lowest(self) -> float | None:
        return min((price for _, price, _ in self.history), default=None)

    @property
    def change(self) -> float:
        """Latest price minus the one before it; negative means it got cheaper."""
        return self.history[-1][1] - self.history[-2][1] if len(self.history) > 1 else 0.0

    @property
    def target_hit(self) -> bool:
        return self.target is not None and self.price is not None and self.price <= self.target

    def record(self, day: str, price: float, store: str) -> None:
        """Remember today's best price (the latest check of a day wins)."""
        if self.history and self.history[-1][0] == day:
            self.history.pop()
        self.history.append((day, price, store))
        del self.history[:-MAX_HISTORY]

    def status(self) -> str:
        if self.price is None:
            return "No price recorded yet"
        if self.target_hit:
            return f"Target reached! Your target was {format_money(self.target, self.currency)}"
        if self.change < 0:
            return f"{format_money(-self.change, self.currency)} cheaper than last time"
        if self.change > 0:
            return f"{format_money(self.change, self.currency)} dearer than last time"
        if self.target is not None:
            gap = format_money(self.price - self.target, self.currency)
            return f"{gap} above your target of {format_money(self.target, self.currency)}"
        return "Price unchanged" if len(self.history) > 1 else "Watching from today"


def find(items: list[WatchItem], query: str, source: str) -> WatchItem | None:
    key = query.strip().casefold()
    return next((i for i in items if i.query.casefold() == key and i.source == source), None)


def dumps(items: list[WatchItem]) -> str:
    return json.dumps([vars(i) for i in items])


def loads(text: str | None) -> list[WatchItem]:
    """Read saved items, skipping anything damaged instead of failing to start the app."""
    try:
        raw = json.loads(text or "[]")
    except ValueError:
        return []
    items = []
    for entry in raw if isinstance(raw, list) else []:
        try:
            items.append(
                WatchItem(
                    query=str(entry["query"]),
                    source=str(entry["source"]),
                    currency=str(entry.get("currency") or "INR"),
                    target=float(entry["target"]) if entry.get("target") else None,
                    history=[(str(d), float(p), str(s)) for d, p, s in entry.get("history") or []],
                )
            )
        except (KeyError, TypeError, ValueError, AttributeError):
            continue
    return items
