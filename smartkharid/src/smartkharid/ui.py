"""The SmartKharid app screen (Flet: one UI for Android, iOS, Windows, macOS, Linux and web)."""

from __future__ import annotations

import json
import os
from datetime import date

import flet as ft

from . import watchlist
from .formatting import format_count, format_money
from .models import PRESETS, Comparison, Offer, ProductDetails, Review, ScoredOffer, Weights
from .report import courier_text, share_text, table_rows
from .scoring import (
    BADGE_CHEAPEST,
    BADGE_FASTEST,
    BADGE_OUT_OF_STOCK,
    BADGE_RECOMMENDED,
    BADGE_TOP_RATED,
    BADGE_TRUSTED,
    SORTS,
    sort_offers,
)
from .service import compare, fetch_details, fetch_offers, merge_offers
from .sources import DemoSource, SerpApiShoppingSource, Source
from .sources.demo import SUGGESTIONS

APP_NAME = "SmartKharid"
PREF = "smartkharid."
SOURCE_DEMO = "demo"
SOURCE_SERPAPI = "serpapi"
COUNTRIES = {"in": "India (₹)", "us": "United States ($)", "gb": "United Kingdom (£)", "ae": "UAE (AED)"}

BADGE_COLORS = {
    BADGE_RECOMMENDED: ft.Colors.GREEN_700,
    BADGE_CHEAPEST: ft.Colors.BLUE_700,
    BADGE_TOP_RATED: ft.Colors.AMBER_800,
    BADGE_FASTEST: ft.Colors.PURPLE_600,
    BADGE_TRUSTED: ft.Colors.CYAN_800,
    BADGE_OUT_OF_STOCK: ft.Colors.ERROR,  # theme-aware, stays readable in dark mode
}
MAX_RECENT = 8
TABLE_ROW_HEIGHT = 46
CRITERIA = [
    ("price", "Price", ft.Icons.CURRENCY_RUPEE),
    ("reviews", "Customer reviews", ft.Icons.STAR_OUTLINE),
    ("delivery", "Fast delivery", ft.Icons.LOCAL_SHIPPING_OUTLINED),
    ("trust", "Seller trust", ft.Icons.VERIFIED_USER_OUTLINED),
]


def _badge(label: str) -> ft.Control:
    color = BADGE_COLORS.get(label, ft.Colors.GREY_700)
    return ft.Container(
        content=ft.Text(label, size=11, weight=ft.FontWeight.W_600, color=color),
        bgcolor=ft.Colors.with_opacity(0.12, color),
        border_radius=20,
        padding=ft.Padding.symmetric(horizontal=8, vertical=3),
    )


def _rating(s: ScoredOffer) -> ft.Control:
    o = s.offer
    if o.rating is None or o.review_count <= 0:
        return ft.Text("No reviews yet", size=13, color=ft.Colors.ON_SURFACE_VARIANT)
    return ft.Row(
        [
            ft.Icon(ft.Icons.STAR_ROUNDED, color=ft.Colors.AMBER_700, size=18),
            ft.Text(f"{o.rating:.1f}", size=13, weight=ft.FontWeight.BOLD),
            ft.Text(f"({format_count(o.review_count)} reviews)", size=13, color=ft.Colors.ON_SURFACE_VARIANT),
        ],
        spacing=3,
        wrap=True,
    )


def _delivery(s: ScoredOffer) -> ft.Control:
    days = s.offer.delivery_days
    text = "Delivery time n/a" if days is None else "Tomorrow" if days <= 1 else f"{days} days"
    return ft.Row(
        [
            ft.Icon(ft.Icons.LOCAL_SHIPPING_OUTLINED, size=16, color=ft.Colors.ON_SURFACE_VARIANT),
            ft.Text(text, size=13, color=ft.Colors.ON_SURFACE_VARIANT),
        ],
        spacing=4,
        tight=True,
    )


def _price_block(s: ScoredOffer, size: int) -> ft.Control:
    o = s.offer
    lines: list[ft.Control] = [
        ft.Text(format_money(o.total_price, o.currency), size=size, weight=ft.FontWeight.BOLD)
    ]
    if o.discount_percent:
        lines.append(
            ft.Text(
                spans=[
                    ft.TextSpan(
                        format_money(o.mrp, o.currency),
                        ft.TextStyle(
                            decoration=ft.TextDecoration.LINE_THROUGH, color=ft.Colors.ON_SURFACE_VARIANT
                        ),
                    ),
                    ft.TextSpan(f"  {o.discount_percent}% off", ft.TextStyle(color=ft.Colors.PRIMARY)),
                ],
                size=11,
            )
        )
    if o.shipping > 0:
        lines.append(
            ft.Text(
                f"incl. {format_money(o.shipping, o.currency)} shipping",
                size=11,
                color=ft.Colors.ON_SURFACE_VARIANT,
            )
        )
    return ft.Column(lines, spacing=0, tight=True, horizontal_alignment=ft.CrossAxisAlignment.END)


def _breakdown(s: ScoredOffer) -> ft.Control:
    parts = [
        ("Price", s.price_score),
        ("Reviews", s.review_score),
        ("Delivery", s.delivery_score),
        ("Trust", s.trust_score),
    ]
    return ft.Text(
        "  ·  ".join(f"{name} {round(v * 100)}" for name, v in parts),
        size=11,
        color=ft.Colors.ON_SURFACE_VARIANT,
    )


def _fact(icon, text: str) -> ft.Control:
    return ft.Row(
        [
            ft.Icon(icon, size=16, color=ft.Colors.ON_SURFACE_VARIANT),
            ft.Text(text, size=12, expand=True, max_lines=2, overflow=ft.TextOverflow.ELLIPSIS),
        ],
        spacing=6,
    )


def _seller_text(o: Offer) -> str:
    if o.seller_rating is not None:
        return f"Seller: {o.seller or 'name not shown'}, rated {o.seller_rating:.1f}/5"
    return f"Seller: {o.seller} (rating not shown)" if o.seller else "Seller: not shown"


def _offer_facts(o: Offer) -> list[ft.Control]:
    """Who sells it, who delivers it, and on what terms."""
    facts = [
        _fact(ft.Icons.PERSON_OUTLINE, _seller_text(o)),
        _fact(ft.Icons.INVENTORY_2_OUTLINED, f"Delivered by: {courier_text(o)}"),
    ]
    if o.coupon:
        facts.append(_fact(ft.Icons.LOCAL_OFFER_OUTLINED, o.coupon))
    if o.perks:
        facts.append(_fact(ft.Icons.ASSIGNMENT_RETURN_OUTLINED, ", ".join(o.perks)))
    return facts


def _stars(rating: float | None, size: int = 14) -> ft.Control:
    rating = rating or 0
    icons = []
    for i in range(1, 6):
        if rating >= i - 0.25:
            icon = ft.Icons.STAR_ROUNDED
        elif rating >= i - 0.75:
            icon = ft.Icons.STAR_HALF_ROUNDED
        else:
            icon = ft.Icons.STAR_BORDER_ROUNDED
        icons.append(ft.Icon(icon, size=size, color=ft.Colors.AMBER_700))
    return ft.Row(icons, spacing=0, tight=True)


def _muted(text: str, size: int = 12, **kwargs) -> ft.Text:
    return ft.Text(text, size=size, color=ft.Colors.ON_SURFACE_VARIANT, **kwargs)


def _image(url: str | None, size: int) -> ft.Control:
    placeholder = ft.Icon(ft.Icons.INVENTORY_2_OUTLINED, size=size // 2, color=ft.Colors.ON_SURFACE_VARIANT)
    content = (
        ft.Image(src=url, fit=ft.BoxFit.CONTAIN, width=size, height=size, error_content=placeholder)
        if url
        else placeholder
    )
    return ft.Container(
        content,
        width=size,
        height=size,
        bgcolor=ft.Colors.WHITE if url else ft.Colors.SURFACE_CONTAINER_HIGHEST,
        border_radius=12,
        alignment=ft.Alignment.CENTER,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
    )


def _section(title: str, icon, controls: list[ft.Control]) -> ft.Control:
    return ft.ExpansionTile(
        title=ft.Text(title, weight=ft.FontWeight.W_600, size=15),
        leading=ft.Icon(icon, size=20),
        tile_padding=ft.Padding.symmetric(horizontal=4),
        controls_padding=ft.Padding.only(left=4, right=4, bottom=8),
        expanded_cross_axis_alignment=ft.CrossAxisAlignment.START,
        controls=controls,
    )


def _review(r: Review) -> ft.Control:
    meta = " · ".join(x for x in (r.author, r.source, r.date) if x)
    lines: list[ft.Control] = []
    if r.rating is not None:
        lines.append(_stars(r.rating, 13))
    if r.title:
        lines.append(ft.Text(r.title, weight=ft.FontWeight.W_600, size=13))
    lines.append(ft.Text(r.text, size=13))
    if meta:
        lines.append(_muted(meta, 11))
    return ft.Container(
        ft.Column(lines, spacing=4),
        padding=10,
        border_radius=10,
        bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
    )


def _record_lowest(item: watchlist.WatchItem, c: Comparison) -> bool:
    """Save the lowest in-stock price of a comparison. False when there is none."""
    offers = [s.offer for s in c.ranked if s.offer.in_stock]
    if not offers:
        return False
    cheapest = min(offers, key=lambda o: o.total_price)
    item.currency = cheapest.currency
    item.record(date.today().isoformat(), cheapest.total_price, cheapest.store)  # noqa: DTZ011 -- local day
    return True


def _load_recent(text: str | None) -> list[str]:
    try:
        saved = json.loads(text or "[]")
    except ValueError:
        return []
    return [q for q in saved if isinstance(q, str)][:MAX_RECENT] if isinstance(saved, list) else []


class SmartKharidApp:
    def __init__(self, page: ft.Page):
        self.page = page
        self.prefs = ft.SharedPreferences()
        self.share_service = ft.Share()
        self.clipboard = ft.Clipboard()

        self.source_mode = SOURCE_DEMO
        self.serpapi_key = os.environ.get("SERPAPI_KEY", "")
        self.country = "in"
        self.weights = PRESETS["Balanced"]

        self.full_details = True  # live mode: one extra SerpApi search for specs, reviews, photos

        self.query = ""
        self.offers = []
        self.errors: dict[str, str] = {}
        self.loading = False
        self.search_seq = 0  # ignores product details that arrive after a newer search started
        self.details: ProductDetails | None = None
        self.details_loading = False
        self.sort_by = "best"
        self.view = "cards"
        self.watched: list[watchlist.WatchItem] = []
        self.checking_prices = False
        self.recent: list[str] = []

        self.search_field = ft.TextField(
            hint_text="e.g. iPhone 15 128GB",
            label="Search a product",
            prefix_icon=ft.Icons.SEARCH,
            border_radius=12,
            expand=True,
            # On phones an autofocused field pops the keyboard over the screen at launch.
            autofocus=page.platform not in (ft.PagePlatform.ANDROID, ft.PagePlatform.IOS),
            on_submit=self.on_search,
        )
        self.search_button = ft.FilledButton(
            "Compare", icon=ft.Icons.COMPARE_ARROWS, on_click=self.on_search, height=48
        )
        self.source_label = ft.Text(size=12, color=ft.Colors.ON_SURFACE_VARIANT)
        self.sliders = {
            key: ft.Slider(
                min=0,
                max=10,
                divisions=10,
                label="{value}",
                on_change_end=self.on_weights_change,
            )
            for key, _, _ in CRITERIA
        }
        self.priority_summary = ft.Text(size=12, color=ft.Colors.ON_SURFACE_VARIANT)
        self.results = ft.Column(spacing=12)

    # ---------- setup ----------

    async def start(self):
        page = self.page
        page.title = APP_NAME
        page.theme = ft.Theme(color_scheme_seed=ft.Colors.TEAL)
        page.dark_theme = ft.Theme(color_scheme_seed=ft.Colors.TEAL)
        page.theme_mode = ft.ThemeMode.SYSTEM
        page.scroll = ft.ScrollMode.AUTO
        page.padding = 0
        page.appbar = ft.AppBar(
            leading=ft.IconButton(ft.Icons.HOME_OUTLINED, tooltip="Home", on_click=self.go_home),
            title=ft.Text(APP_NAME, weight=ft.FontWeight.BOLD),
            actions=[
                ft.IconButton(ft.Icons.SETTINGS_OUTLINED, tooltip="Settings", on_click=self.open_settings)
            ],
        )

        await self.load_settings()
        self.sync_sliders()
        self.update_source_label()
        self.render()

        body = ft.Column(
            [
                ft.Row([self.search_field, self.search_button], spacing=8),
                self.source_label,
                self.priorities_panel(),
                self.results,
            ],
            spacing=14,
        )
        page.add(
            ft.SafeArea(
                ft.ResponsiveRow(
                    [ft.Container(body, padding=16, col={"xs": 12, "md": 10, "lg": 8, "xl": 7})],
                    alignment=ft.MainAxisAlignment.CENTER,
                )
            )
        )

    def priorities_panel(self) -> ft.Control:
        presets = ft.Row(
            [ft.OutlinedButton(name, on_click=self.on_preset, data=name) for name in PRESETS],
            wrap=True,
            spacing=8,
            run_spacing=8,
        )
        # Label above a full-width slider, so the slider is wide enough to drag on a phone.
        rows = [
            ft.Column(
                [ft.Row([ft.Icon(icon, size=20), ft.Text(label)], spacing=8), self.sliders[key]],
                spacing=0,
            )
            for key, label, icon in CRITERIA
        ]
        return ft.ExpansionTile(
            title=ft.Text("Your priorities", weight=ft.FontWeight.W_600),
            subtitle=self.priority_summary,
            leading=ft.Icon(ft.Icons.TUNE),
            controls=[
                ft.Container(
                    ft.Column([presets, *rows], spacing=4),
                    padding=ft.Padding.only(left=16, right=16, bottom=12),
                )
            ],
        )

    # ---------- settings ----------

    async def load_settings(self):
        p = self.prefs
        self.source_mode = await p.get(PREF + "source") or self.source_mode
        self.serpapi_key = await p.get(PREF + "serpapi_key") or self.serpapi_key
        self.country = await p.get(PREF + "country") or self.country
        full = await p.get(PREF + "full_details")
        if isinstance(full, bool):
            self.full_details = full
        self.watched = watchlist.loads(await p.get(PREF + "watchlist"))
        self.recent = _load_recent(await p.get(PREF + "recent"))
        saved = await p.get(PREF + "weights")
        if isinstance(saved, str):
            try:
                self.weights = Weights(*(float(x) for x in saved.split(",")))
            except (TypeError, ValueError):
                pass

    async def save_settings(self):
        p = self.prefs
        await p.set(PREF + "source", self.source_mode)
        await p.set(PREF + "serpapi_key", self.serpapi_key)
        await p.set(PREF + "country", self.country)
        await p.set(PREF + "full_details", self.full_details)
        await self.save_weights()

    async def save_weights(self):
        w = self.weights
        await self.prefs.set(PREF + "weights", f"{w.price},{w.reviews},{w.delivery},{w.trust}")

    def update_source_label(self):
        if self.source_mode == SOURCE_SERPAPI:
            self.source_label.value = (
                f"Live prices: Google Shopping ({COUNTRIES.get(self.country, self.country)})"
            )
        else:
            self.source_label.value = (
                "Demo mode: sample prices for a few products. Add a SerpApi key in Settings for live prices."
            )

    def build_sources(self) -> list[Source]:
        if self.source_mode == SOURCE_SERPAPI:
            return [
                SerpApiShoppingSource(self.serpapi_key, country=self.country, full_details=self.full_details)
            ]
        return [DemoSource()]

    def open_settings(self, e):
        source = ft.Dropdown(
            label="Price data",
            value=self.source_mode,
            expand=True,
            options=[
                ft.DropdownOption(key=SOURCE_DEMO, text="Demo (sample prices)"),
                ft.DropdownOption(key=SOURCE_SERPAPI, text="Live (Google Shopping)"),
            ],
        )
        key = ft.TextField(
            label="SerpApi API key",
            value=self.serpapi_key,
            password=True,
            can_reveal_password=True,
        )
        country = ft.Dropdown(
            label="Country",
            value=self.country,
            expand=True,
            options=[ft.DropdownOption(key=k, text=v) for k, v in COUNTRIES.items()],
        )
        full_details = ft.Switch(label="Full product details (live mode)", value=self.full_details)

        async def save(_):
            self.source_mode = source.value or SOURCE_DEMO
            self.serpapi_key = (key.value or "").strip()
            self.country = country.value or "in"
            self.full_details = bool(full_details.value)
            await self.save_settings()
            self.page.pop_dialog()
            self.update_source_label()
            if self.query:
                await self.run_search()
            else:
                self.render()
                self.page.update()

        self.page.show_dialog(
            ft.AlertDialog(
                scrollable=True,  # the keyboard leaves little room on phones
                inset_padding=ft.Padding.symmetric(horizontal=16, vertical=24),
                title=ft.Text("Settings"),
                content=ft.Column(
                    [
                        ft.Row([source]),
                        key,
                        ft.Row([country]),
                        full_details,
                        ft.Text(
                            "Live mode compares prices, ratings and reviews from Amazon, Flipkart, "
                            "Croma and hundreds of other stores listed on Google Shopping. "
                            "Full product details (photos, description, specifications, reviews) "
                            "use one more SerpApi search per product. "
                            "Get a free API key at serpapi.com. The key is stored only on this device.",
                            size=12,
                            color=ft.Colors.ON_SURFACE_VARIANT,
                        ),
                    ],
                    tight=True,
                    spacing=12,
                    width=420,
                ),
                actions=[
                    ft.TextButton("Cancel", on_click=lambda _: self.page.pop_dialog()),
                    ft.FilledButton("Save", on_click=save),
                ],
            )
        )

    # ---------- priorities ----------

    def sync_sliders(self):
        for key, _, _ in CRITERIA:
            self.sliders[key].value = getattr(self.weights, key)
        n = self.weights.normalized()
        self.priority_summary.value = " · ".join(
            f"{label.split()[-1].capitalize()} {round(getattr(n, key) * 100)}%" for key, label, _ in CRITERIA
        )

    async def on_weights_change(self, e):
        self.weights = Weights(**{key: float(self.sliders[key].value) for key, _, _ in CRITERIA})
        self.sync_sliders()
        if not self.loading:  # a running search renders with the new weights when it finishes
            self.render()
        await self.save_weights()

    async def on_preset(self, e):
        self.weights = PRESETS[e.control.data]
        self.sync_sliders()
        if not self.loading:
            self.render()
        await self.save_weights()

    # ---------- search ----------

    async def on_search(self, e=None):
        query = (self.search_field.value or "").strip()
        if not query or self.loading:
            return
        self.query = query
        self.recent = [query, *(q for q in self.recent if q.casefold() != query.casefold())][:MAX_RECENT]
        await self.prefs.set(PREF + "recent", json.dumps(self.recent))
        await self.run_search()

    async def go_home(self, e=None):
        self.search_seq += 1  # drop product details still on their way
        self.query, self.search_field.value = "", ""
        self.details, self.details_loading = None, False
        if not self.loading:
            self.render()

    async def on_suggestion(self, e):
        self.search_field.value = e.control.data
        await self.on_search()

    async def run_search(self):
        self.search_seq += 1
        seq = self.search_seq
        self.details, self.details_loading = None, False
        self.loading = True
        self.search_field.disabled = True  # drops focus, which hides the phone keyboard
        self.search_button.disabled = True
        self.results.controls = [
            ft.Container(
                ft.Column(
                    [ft.ProgressRing(), ft.Text(f"Checking stores for “{self.query}”…")],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                padding=40,
                alignment=ft.Alignment.CENTER,
            )
        ]
        self.page.update()
        sources = self.build_sources()
        try:
            fetched = await fetch_offers(self.query, sources)
            self.offers, self.errors = fetched.offers, fetched.errors
        finally:
            self.loading = False
            self.search_field.disabled = False
            self.search_button.disabled = False
        if seq != self.search_seq:  # the buyer went home while the stores were being checked
            self.render()
            self.page.update()
            return
        comparison = compare(self.query, self.offers, self.weights, self.errors)
        self.details_loading = bool(comparison.ranked)
        self.render()  # prices first; the product details follow when they arrive
        self.page.update()
        if not comparison.ranked:
            return
        details, error = await fetch_details(self.query, comparison, sources)
        if seq != self.search_seq:
            return
        self.details_loading = False
        self.details = details
        if details and details.store_offers:
            self.offers = merge_offers(self.offers, details.store_offers)
        if error and details is None:
            self.errors = {**self.errors, "Product details": error}
        await self.record_price()
        self.render()
        self.page.update()

    # ---------- results ----------

    def render(self):
        if not self.query:
            self.results.controls = [self.welcome()]
            return
        comparison = compare(self.query, self.offers, self.weights, self.errors)
        controls: list[ft.Control] = [self.error_banner(name, msg) for name, msg in comparison.errors.items()]
        if not comparison.ranked:
            if not comparison.errors:  # with errors, the banner already says what went wrong
                controls.append(self.empty_state())
        else:
            if self.details_loading or self.details:
                controls.append(self.product_card())
            if comparison.recommended:
                controls.append(self.recommendation_card(comparison))
            controls.append(self.actions_bar())
            controls.append(self.summary_line(comparison))
            controls.append(self.view_bar())
            ranked = sort_offers(comparison.ranked, self.sort_by)
            if self.view == "table":
                controls.append(self.compare_table(ranked))
            else:
                controls += [
                    self.offer_card(i, s, comparison.other_sellers.get(s.offer.store, []))
                    for i, s in enumerate(ranked, 1)
                ]
            controls.append(
                ft.Text(
                    "Prices and stock change often. Confirm the final price on the store before paying.",
                    size=11,
                    italic=True,
                    color=ft.Colors.ON_SURFACE_VARIANT,
                )
            )
        self.results.controls = controls

    # ---------- sort, table, share ----------

    def view_bar(self) -> ft.Control:
        return ft.Row(
            [
                ft.Dropdown(
                    label="Sort by",
                    value=self.sort_by,
                    options=[ft.DropdownOption(key=k, text=v) for k, v in SORTS.items()],
                    on_select=self.on_sort,
                    width=180,
                    dense=True,
                ),
                ft.SegmentedButton(
                    segments=[
                        ft.Segment(value="cards", label="Cards", icon=ft.Icon(ft.Icons.VIEW_AGENDA_OUTLINED)),
                        ft.Segment(value="table", label="Table", icon=ft.Icon(ft.Icons.TABLE_CHART_OUTLINED)),
                    ],
                    selected=[self.view],
                    show_selected_icon=False,
                    on_change=self.on_view,
                ),
            ],
            wrap=True,
            spacing=10,
            run_spacing=10,
        )

    async def on_sort(self, e):
        self.sort_by = e.control.value or "best"
        self.render()

    async def on_view(self, e):
        self.view = next(iter(e.control.selected), "cards")
        self.render()

    def compare_table(self, ranked: list[ScoredOffer]) -> ft.Control:
        """All platforms side by side. The labels stay put while the stores scroll sideways."""

        def cell(content: ft.Control, width: int, shade: bool, best: bool = False) -> ft.Control:
            color = ft.Colors.SURFACE_CONTAINER_LOW if shade else None
            return ft.Container(
                content,
                width=width,
                height=TABLE_ROW_HEIGHT,
                padding=ft.Padding.symmetric(horizontal=8),
                alignment=ft.Alignment.CENTER_LEFT,
                bgcolor=ft.Colors.with_opacity(0.18, ft.Colors.GREEN) if best else color,
            )

        def text(value: str, bold: bool = False) -> ft.Control:
            weight = ft.FontWeight.BOLD if bold else None
            return ft.Text(value, size=12, weight=weight, max_lines=2, overflow=ft.TextOverflow.ELLIPSIS)

        rows = table_rows(ranked)
        labels = [cell(text("Platform", True), 104, False)]
        labels += [cell(_muted(r.label), 104, i % 2 == 0) for i, r in enumerate(rows)]
        labels.append(cell(text(""), 104, False))
        columns = []
        for n, s in enumerate(ranked):
            cells = [cell(text(s.offer.store, True), 132, False)]
            cells += [
                cell(text(r.cells[n], n in r.best), 132, i % 2 == 0, n in r.best) for i, r in enumerate(rows)
            ]
            cells.append(
                cell(ft.TextButton("Open store", url=s.offer.url, disabled=not s.offer.url), 132, False)
            )
            columns.append(ft.Column(cells, spacing=0))
        return ft.Column(
            [
                ft.Card(
                    ft.Container(
                        ft.Row(
                            [
                                ft.Column(labels, spacing=0),
                                ft.Row(columns, spacing=0, scroll=ft.ScrollMode.ALWAYS, expand=True),
                            ],
                            spacing=0,
                            vertical_alignment=ft.CrossAxisAlignment.START,
                        ),
                        padding=8,
                    )
                ),
                _muted("Swipe sideways for more platforms. Green marks the best value in a row.", 11),
            ],
            spacing=4,
        )

    def actions_bar(self) -> ft.Control:
        item = watchlist.find(self.watched, self.query, self.source_mode)
        return ft.Row(
            [
                ft.OutlinedButton(
                    "Watching price" if item else "Watch price",
                    icon=ft.Icons.FAVORITE if item else ft.Icons.FAVORITE_BORDER,
                    on_click=self.open_watch_dialog,
                ),
                ft.OutlinedButton("Share", icon=ft.Icons.SHARE, on_click=self.on_share),
            ],
            wrap=True,
            spacing=10,
        )

    async def on_share(self, e):
        comparison = compare(self.query, self.offers, self.weights)
        text = share_text(comparison, sample=self.source_mode == SOURCE_DEMO)
        try:
            await self.share_service.share_text(text, subject=f"{self.query}: price comparison")
        except Exception:  # noqa: BLE001 -- some desktops have no share sheet
            await self.clipboard.set(text)
            self.page.show_dialog(ft.SnackBar("Comparison copied. Paste it anywhere to share."))

    # ---------- watchlist ----------

    async def save_watchlist(self):
        await self.prefs.set(PREF + "watchlist", watchlist.dumps(self.watched))

    async def record_price(self):
        """Add today's lowest price to the history if this product is being watched."""
        item = watchlist.find(self.watched, self.query, self.source_mode)
        if item and _record_lowest(item, compare(self.query, self.offers, self.weights)):
            await self.save_watchlist()

    def open_watch_dialog(self, e):
        existing = watchlist.find(self.watched, self.query, self.source_mode)
        target = ft.TextField(
            label="Target price (optional)",
            value=f"{existing.target:.0f}" if existing and existing.target else "",
            keyboard_type=ft.KeyboardType.NUMBER,
            input_filter=ft.NumbersOnlyInputFilter(),
        )

        async def save(_):
            item = existing or watchlist.WatchItem(self.query, self.source_mode)
            item.target = float(target.value) if target.value else None
            _record_lowest(item, compare(self.query, self.offers, self.weights))
            if existing is None:
                self.watched.insert(0, item)
            await self.save_watchlist()
            self.page.pop_dialog()
            self.render()
            self.page.update()  # Flet only refreshes the dialog by itself

        async def stop(_):
            self.page.pop_dialog()
            await self.stop_watching(existing)

        actions = [ft.TextButton("Cancel", on_click=lambda _: self.page.pop_dialog())]
        if existing:
            actions.append(ft.TextButton("Stop watching", on_click=stop))
        actions.append(ft.FilledButton("Save", on_click=save))
        self.page.show_dialog(
            ft.AlertDialog(
                scrollable=True,
                inset_padding=ft.Padding.symmetric(horizontal=16, vertical=24),
                title=ft.Text("Watch price"),
                content=ft.Column(
                    [
                        ft.Text(self.query, weight=ft.FontWeight.W_600),
                        target,
                        _muted(
                            "The lowest price is saved on this device each time you compare this product "
                            "or tap “Check prices” on the home screen. The app cannot check in the background."
                        ),
                    ],
                    tight=True,
                    spacing=12,
                    width=420,
                ),
                actions=actions,
            )
        )

    async def stop_watching(self, item: watchlist.WatchItem):
        self.watched.remove(item)
        await self.save_watchlist()
        self.render()
        self.page.update()

    async def check_prices(self, e):
        """Refresh every watched product of the current mode (one search each in live mode)."""
        if self.checking_prices:
            return
        self.checking_prices = True
        self.render()
        self.page.update()
        failed = []
        try:
            for item in [i for i in self.watched if i.source == self.source_mode]:
                fetched = await fetch_offers(item.query, self.build_sources())
                if not _record_lowest(item, compare(item.query, fetched.offers, self.weights)):
                    failed.append(item.query)
            await self.save_watchlist()
        finally:
            self.checking_prices = False
        self.render()
        if failed:
            self.page.show_dialog(ft.SnackBar("No price found for: " + ", ".join(failed)))

    def watchlist_section(self) -> list[ft.Control]:
        items = [i for i in self.watched if i.source == self.source_mode]
        if not items:
            return []
        live = self.source_mode == SOURCE_SERPAPI
        label = (
            f"Check prices ({len(items)} search{'es' if len(items) > 1 else ''})" if live else "Check prices"
        )
        header = ft.Row(
            [
                ft.Text("Your watchlist", size=16, weight=ft.FontWeight.BOLD, expand=True),
                ft.TextButton(
                    "Checking…" if self.checking_prices else label,
                    icon=ft.Icons.REFRESH,
                    disabled=self.checking_prices,
                    on_click=self.check_prices,
                ),
            ]
        )
        return [header, *(self.watch_card(i) for i in items)]

    def watch_card(self, item: watchlist.WatchItem) -> ft.Control:
        good = item.target_hit or item.change < 0
        color = ft.Colors.GREEN_700 if good else ft.Colors.ON_SURFACE_VARIANT
        lines: list[ft.Control] = [
            ft.Text(item.query, weight=ft.FontWeight.W_600, max_lines=2, overflow=ft.TextOverflow.ELLIPSIS)
        ]
        if item.price is not None:
            lines.append(ft.Text(f"{format_money(item.price, item.currency)} on {item.store}", size=13))
        lines.append(ft.Text(item.status(), size=12, color=color))
        if len(item.history) > 1:
            lines.append(_muted(f"Lowest seen: {format_money(item.lowest, item.currency)}", 11))

        async def remove(_):
            await self.stop_watching(item)

        return ft.Card(
            ft.Container(
                ft.Row(
                    [
                        ft.Column(lines, spacing=2, expand=True),
                        ft.TextButton("Compare", data=item.query, on_click=self.on_suggestion),
                        ft.IconButton(ft.Icons.DELETE_OUTLINE, tooltip="Stop watching", on_click=remove),
                    ]
                ),
                padding=ft.Padding.only(left=14, top=10, right=4, bottom=10),
            )
        )

    def search_chips(self, queries: list[str], icon) -> ft.Control:
        return ft.Row(
            [
                ft.Chip(label=q, leading=ft.Icon(icon, size=16), data=q, on_click=self.on_suggestion)
                for q in queries
            ],
            wrap=True,
            spacing=8,
            run_spacing=8,
        )

    def suggestion_chips(self) -> ft.Control:
        return self.search_chips(SUGGESTIONS, ft.Icons.SEARCH)

    def welcome(self) -> ft.Control:
        steps = [
            (ft.Icons.SEARCH, "Type the product you want to buy."),
            (
                ft.Icons.STOREFRONT_OUTLINED,
                "See price, delivery time and company, seller rating and reviews from every platform.",
            ),
            (ft.Icons.THUMB_UP_OUTLINED, "Get the best place to buy it, with the reasons."),
        ]
        recent: list[ft.Control] = []
        if self.recent:
            recent = [
                ft.Text("Recent searches", weight=ft.FontWeight.W_600),
                self.search_chips(self.recent, ft.Icons.HISTORY),
            ]
        return ft.Column(
            [
                *self.watchlist_section(),
                ft.Text("Find the best store to buy from", size=22, weight=ft.FontWeight.BOLD),
                *[
                    ft.Row([ft.Icon(icon, color=ft.Colors.PRIMARY), ft.Text(text, expand=True)])
                    for icon, text in steps
                ],
                ft.Container(height=4),
                *recent,
                ft.Text(
                    "Try one of these:" if self.source_mode == SOURCE_DEMO else "Popular searches:",
                    weight=ft.FontWeight.W_600,
                ),
                self.suggestion_chips(),
            ],
            spacing=10,
        )

    def empty_state(self) -> ft.Control:
        hint = (
            "The demo catalog only has a few products. "
            "Try one of these, or switch to live prices in Settings:"
            if self.source_mode == SOURCE_DEMO
            else "Try a shorter or more general name (brand + model), e.g. “iPhone 15 128GB”."
        )
        items: list[ft.Control] = [
            ft.Icon(ft.Icons.SEARCH_OFF, size=40, color=ft.Colors.ON_SURFACE_VARIANT),
            ft.Text(f"No store listings found for “{self.query}”.", weight=ft.FontWeight.W_600),
            ft.Text(hint, size=13, color=ft.Colors.ON_SURFACE_VARIANT),
        ]
        if self.source_mode == SOURCE_DEMO:
            items.append(self.suggestion_chips())
        return ft.Container(ft.Column(items, spacing=8), padding=ft.Padding.symmetric(vertical=24))

    def error_banner(self, source: str, message: str) -> ft.Control:
        return ft.Container(
            ft.Row(
                [
                    ft.Icon(ft.Icons.WARNING_AMBER_ROUNDED, color=ft.Colors.ORANGE_800),
                    ft.Text(f"{source}: {message}", expand=True, size=13),
                ]
            ),
            bgcolor=ft.Colors.with_opacity(0.12, ft.Colors.ORANGE),
            border_radius=10,
            padding=12,
        )

    def summary_line(self, c: Comparison) -> ft.Control:
        stores = len(c.ranked)
        text = f"Compared {stores} store{'s' if stores != 1 else ''}"
        if c.filtered_out:
            plural = "s" if c.filtered_out != 1 else ""
            text += f" · ignored {c.filtered_out} unrelated listing{plural} (accessories, other variants)"
        return ft.Text(text, size=12, color=ft.Colors.ON_SURFACE_VARIANT)

    def product_card(self) -> ft.Control:
        d = self.details
        if d is None:
            loading = ft.Row(
                [
                    ft.ProgressRing(width=18, height=18, stroke_width=2),
                    _muted("Loading product details…", 13),
                ],
                spacing=10,
            )
            return ft.Card(ft.Container(loading, padding=16))

        info: list[ft.Control] = [
            ft.Text(
                d.title, size=17, weight=ft.FontWeight.BOLD, max_lines=3, overflow=ft.TextOverflow.ELLIPSIS
            )
        ]
        if d.brand:
            info.append(_muted(f"Brand: {d.brand}", 13))
        if d.rating is not None:
            rating: list[ft.Control] = [
                ft.Text(f"{d.rating:.1f}", size=14, weight=ft.FontWeight.BOLD),
                _stars(d.rating),
            ]
            if d.review_count:
                rating.append(_muted(f"({format_count(d.review_count)})", 13))
            info.append(ft.Row(rating, spacing=4, wrap=True))
        if d.price_range:
            info.append(ft.Text(d.price_range, size=14, weight=ft.FontWeight.W_600))

        controls: list[ft.Control] = [
            ft.Row(
                [_image(d.images[0] if d.images else None, 104), ft.Column(info, spacing=4, expand=True)],
                vertical_alignment=ft.CrossAxisAlignment.START,
                spacing=14,
            )
        ]
        if d.highlights:
            controls.append(
                ft.Column(
                    [
                        ft.Row(
                            [
                                ft.Icon(ft.Icons.CHECK, size=16, color=ft.Colors.PRIMARY),
                                ft.Text(h, size=13, expand=True),
                            ],
                            vertical_alignment=ft.CrossAxisAlignment.START,
                            spacing=6,
                        )
                        for h in d.highlights[:5]
                    ],
                    spacing=4,
                )
            )

        sections: list[ft.Control] = []
        if len(d.images) > 1:
            photos = ft.Row([_image(url, 140) for url in d.images], scroll=ft.ScrollMode.AUTO, spacing=8)
            sections.append(_section(f"Photos ({len(d.images)})", ft.Icons.PHOTO_LIBRARY_OUTLINED, [photos]))
        if d.description:
            text = ft.Text(d.description, size=13, selectable=True)
            sections.append(_section("Description", ft.Icons.DESCRIPTION_OUTLINED, [text]))
        if len(d.highlights) > 5:
            bullets = [ft.Text("• " + h, size=13) for h in d.highlights]
            sections.append(_section("All highlights", ft.Icons.CHECKLIST, bullets))
        if d.specs:
            rows: list[ft.Control] = []
            for spec in d.specs:
                if spec.title:
                    heading = ft.Text(spec.title, weight=ft.FontWeight.BOLD, size=13)
                    rows.append(ft.Container(heading, padding=ft.Padding.only(top=6)))
                rows += [
                    ft.Row(
                        [_muted(name, 13, expand=2), ft.Text(value, size=13, expand=3, selectable=True)],
                        vertical_alignment=ft.CrossAxisAlignment.START,
                    )
                    for name, value in spec.rows
                ]
            sections.append(_section("Specifications", ft.Icons.LIST_ALT, [ft.Column(rows, spacing=6)]))
        if d.rating_breakdown or d.reviews:
            parts: list[ft.Control] = []
            total = sum(n for _, n in d.rating_breakdown)
            for stars, n in d.rating_breakdown:
                bar = ft.ProgressBar(
                    value=n / total if total else 0, expand=True, bar_height=8, border_radius=4
                )
                count = _muted(format_count(n), 12, width=64, text_align=ft.TextAlign.RIGHT)
                parts.append(
                    ft.Row(
                        [
                            ft.Row(
                                [
                                    ft.Text(str(stars), size=12),
                                    ft.Icon(ft.Icons.STAR_ROUNDED, size=12, color=ft.Colors.AMBER_700),
                                ],
                                spacing=1,
                                width=30,
                            ),
                            bar,
                            count,
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    )
                )
            parts += [_review(r) for r in d.reviews]
            title = "Ratings & reviews" if d.reviews else "Ratings"
            sections.append(_section(title, ft.Icons.RATE_REVIEW_OUTLINED, [ft.Column(parts, spacing=8)]))
        if sections:
            controls.append(ft.Column(sections, spacing=0))

        footer = " ".join(x for x in (f"Details: {d.source}." if d.source else "", d.note) if x)
        if footer:
            controls.append(_muted(footer, 11, italic=True))
        return ft.Card(ft.Container(ft.Column(controls, spacing=10), padding=16))

    def recommendation_card(self, c: Comparison) -> ft.Control:
        s = c.recommended
        o = s.offer
        green = ft.Colors.GREEN_700
        reasons = [
            ft.Row(
                [ft.Icon(ft.Icons.CHECK_CIRCLE, size=18, color=green), ft.Text(r, expand=True, size=14)],
                vertical_alignment=ft.CrossAxisAlignment.START,
                spacing=8,
            )
            for r in c.reasons
        ]
        return ft.Container(
            ft.Column(
                [
                    ft.Row(
                        [
                            ft.Icon(ft.Icons.EMOJI_EVENTS, color=green),
                            ft.Text("Best place to buy", weight=ft.FontWeight.BOLD, color=green),
                            ft.Container(expand=True),
                            ft.Text(f"Score {s.score:.0f}/100", weight=ft.FontWeight.W_600, color=green),
                        ]
                    ),
                    ft.Row(
                        [
                            ft.Text(o.store, size=28, weight=ft.FontWeight.BOLD, expand=True),
                            _price_block(s, 26),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.START,
                    ),
                    ft.Text(
                        o.title,
                        max_lines=2,
                        overflow=ft.TextOverflow.ELLIPSIS,
                        color=ft.Colors.ON_SURFACE_VARIANT,
                    ),
                    ft.Row([_rating(s), _delivery(s)], spacing=16, wrap=True),
                    *_offer_facts(o),
                    ft.Divider(height=8, color=ft.Colors.TRANSPARENT),
                    *reasons,
                    ft.Container(height=4),
                    ft.FilledButton(
                        f"Buy on {o.store}",
                        icon=ft.Icons.OPEN_IN_NEW,
                        url=o.url,
                        disabled=not o.url,
                        style=ft.ButtonStyle(bgcolor=green, color=ft.Colors.WHITE),
                    ),
                ],
                spacing=8,
            ),
            bgcolor=ft.Colors.with_opacity(0.08, ft.Colors.GREEN),
            border=ft.Border.all(1.5, ft.Colors.with_opacity(0.5, ft.Colors.GREEN)),
            border_radius=16,
            padding=18,
        )

    def offer_card(self, rank: int, s: ScoredOffer, others: list[Offer]) -> ft.Control:
        o = s.offer
        left = ft.Column(
            [
                ft.Row(
                    [
                        ft.Text(f"#{rank}", size=13, color=ft.Colors.ON_SURFACE_VARIANT),
                        ft.Text(
                            o.store,
                            size=17,
                            weight=ft.FontWeight.BOLD,
                            expand=True,
                            max_lines=1,
                            overflow=ft.TextOverflow.ELLIPSIS,
                        ),
                    ],
                    spacing=6,
                ),
                ft.Text(o.title, size=12, max_lines=2, overflow=ft.TextOverflow.ELLIPSIS),
                ft.Row([_rating(s), _delivery(s)], spacing=14, wrap=True),
                ft.Row([_badge(b) for b in s.badges], wrap=True, spacing=6, run_spacing=6),
            ],
            spacing=5,
            expand=True,
        )
        right = ft.Column(
            [
                _price_block(s, 18),
                ft.Text(f"Score {s.score:.0f}", size=12, color=ft.Colors.ON_SURFACE_VARIANT),
            ],
            spacing=6,
            horizontal_alignment=ft.CrossAxisAlignment.END,
        )
        return ft.Card(
            ft.Container(
                ft.Column(
                    [
                        ft.Row([left, right], vertical_alignment=ft.CrossAxisAlignment.START),
                        *_offer_facts(o),
                        *([self.other_sellers(o.store, others)] if others else []),
                        ft.ProgressBar(value=s.score / 100, bar_height=6, border_radius=3),
                        ft.Row(
                            [
                                ft.Container(_breakdown(s), expand=True),
                                ft.OutlinedButton(
                                    "Open store", icon=ft.Icons.OPEN_IN_NEW, url=o.url, disabled=not o.url
                                ),
                            ],
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                    ],
                    spacing=8,
                ),
                padding=14,
            ),
            opacity=1.0 if o.in_stock else 0.7,
        )

    def other_sellers(self, store: str, others: list[Offer]) -> ft.Control:
        rows = [
            ft.Row(
                [
                    ft.Column(
                        [
                            ft.Text(_seller_text(o), size=12),
                            _muted(f"{format_money(o.total_price, o.currency)}, {o.title}", 11, max_lines=2),
                        ],
                        spacing=2,
                        expand=True,
                    ),
                    ft.TextButton("Open", url=o.url, disabled=not o.url),
                ]
            )
            for o in others
        ]
        plural = "s" if len(others) > 1 else ""
        return _section(f"{len(others)} more seller{plural} on {store}", ft.Icons.STORE_OUTLINED, rows)


async def main(page: ft.Page):
    await SmartKharidApp(page).start()
