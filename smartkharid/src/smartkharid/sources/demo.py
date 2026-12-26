"""Offline sample catalog so the app works without an API key or internet.

The prices, ratings, sellers, couriers and offers below are illustrative sample data, not
live store data ("Demo ..." sellers do not exist). Switch to a live source in Settings for real prices. Each product also
has a few "noise" listings (covers, other variants) like a real store search returns,
so the matching filter has something to do.
"""

from __future__ import annotations

import asyncio
from dataclasses import replace

from ..details import basic_details, merge
from ..matching import relevance
from ..models import Offer, ProductDetails
from .base import store_search_url
from .demo_details import DETAILS, STAR_SHARE

# fmt: off
# (store, title, price, shipping, rating, reviews, delivery_days, store_rating, in_stock,
#  seller, seller_rating, mrp)
_Row = tuple[
    str, str, float, float, float | None, int, int | None, float | None, bool, str, float | None, float | None
]

# Sample delivery company, bank/coupon offer and buying terms per store.
_STORE_TERMS: dict[str, tuple[str, str, tuple[str, ...]]] = {
    "Amazon": ("Amazon Transportation Services", "5% back with a demo bank card", ("Cash on Delivery", "7-day replacement")),
    "Flipkart": ("Ekart", "₹750 off with a demo bank card", ("Cash on Delivery", "7-day replacement")),
    "Meesho": ("Valmo", "", ("Cash on Delivery", "7-day returns")),
    "Croma": ("Blue Dart", "", ("Store pickup", "7-day replacement")),
    "Reliance Digital": ("Delhivery", "", ("Store pickup", "7-day replacement")),
    "Vijay Sales": ("Delhivery", "", ("Store pickup", "No returns")),
    "JioMart": ("Delhivery", "Coupon DEMO100: ₹100 off", ("Cash on Delivery", "7-day returns")),
    "Tata CLiQ": ("Blue Dart", "", ("7-day returns",)),
    "Myntra": ("Ekart", "", ("Cash on Delivery", "14-day returns")),
    "Ajio": ("Delhivery", "Coupon DEMO10: 10% off", ("Cash on Delivery", "7-day returns")),
}

CATALOG: dict[str, list[_Row]] = {
    "iPhone 15 128GB": [
        ("Amazon", "Apple iPhone 15 (128 GB) - Black", 61499, 0, 4.5, 8421, 2, 4.4, True, "Demo Electronics", 4.5, 69900),
        ("Flipkart", "Apple iPhone 15 (Black, 128 GB)", 60999, 0, 4.6, 125310, 3, 4.3, True, "Demo Mobile Hub", 4.4, 69900),
        ("Croma", "Apple iPhone 15 (128GB, Black)", 62490, 0, 4.4, 512, 1, 4.2, True, "Croma", 4.3, 69900),
        ("Reliance Digital", "Apple iPhone 15 128 GB, Black", 61990, 0, 4.3, 214, 2, 4.1, True, "Reliance Digital", 4.2, 69900),
        ("Vijay Sales", "Apple iPhone 15 128GB Black", 60490, 99, 4.0, 38, 5, 3.9, True, "Vijay Sales", 4.0, 69900),
        ("JioMart", "Apple iPhone 15 128 GB Black", 59990, 0, 4.2, 96, 4, 3.8, False, "Demo Retail", 3.9, 69900),
        ("Amazon", "Spigen Liquid Air Case for iPhone 15 - Matte Black", 1299, 0, 4.4, 3120, 2, 4.4, True, "Demo Electronics", 4.5, None),
        ("Flipkart", "Apple iPhone 15 Plus (Black, 128 GB)", 69999, 0, 4.6, 40211, 3, 4.3, True, "Demo Mobile Hub", 4.4, None),
        ("Croma", "Apple iPhone 15 (256GB, Black)", 71990, 0, 4.4, 133, 1, 4.2, True, "Croma", 4.3, None),
        ("Amazon", "Apple iPhone 15 (128 GB) - Blue", 60799, 0, 4.5, 8421, 4, 4.4, True, "Demo Gadget Store", 3.4, 69900),
        ("Meesho", "Apple iPhone 15 128GB Black Smartphone", 59299, 0, 3.7, 52, 7, 3.8, True, "Demo Wholesale Mart", 3.5, 69900),
    ],
    "Samsung Galaxy S24 256GB": [
        ("Amazon", "Samsung Galaxy S24 5G AI Smartphone (Onyx Black, 8GB, 256GB Storage)", 64999, 0, 4.3, 3212, 2, 4.4, True, "Demo Electronics", 4.5, 79999),
        ("Flipkart", "SAMSUNG Galaxy S24 5G (Onyx Black, 256 GB) (8 GB RAM)", 59999, 0, 4.4, 18765, 4, 4.3, True, "Demo Mobile Hub", 4.4, 79999),
        ("Croma", "Samsung Galaxy S24 5G (8GB RAM, 256GB, Onyx Black)", 62999, 0, 4.2, 301, 1, 4.2, True, "Croma", 4.3, 79999),
        ("Reliance Digital", "Samsung Galaxy S24 5G 256 GB, 8 GB RAM, Onyx Black", 63499, 0, 4.1, 120, 2, 4.1, True, "Reliance Digital", 4.2, 79999),
        ("Tata CLiQ", "Samsung Galaxy S24 5G (8GB RAM, 256GB, Onyx Black)", 61490, 0, 3.9, 44, 6, 4.0, True, "Demo Lifestyle", 4.0, 79999),
        ("Amazon", "Samsung Galaxy S24 Ultra 5G (Titanium Gray, 12GB, 256GB)", 109999, 0, 4.4, 5120, 2, 4.4, True, "Demo Electronics", 4.5, None),
        ("Flipkart", "Tempered Glass Screen Protector for Samsung Galaxy S24 256GB", 349, 40, 4.0, 2210, 5, 4.3, True, "Demo Mobile Hub", 4.4, None),
    ],
    "Sony WH-1000XM5": [
        ("Amazon", "Sony WH-1000XM5 Wireless Noise Cancelling Headphones, 30Hrs Battery, Black", 26990, 0, 4.4, 9874, 1, 4.4, True, "Demo Electronics", 4.5, 34990),
        ("Flipkart", "SONY WH-1000XM5 Bluetooth Headset (Black, On the Ear)", 27489, 0, 4.5, 6105, 3, 4.3, True, "Demo Mobile Hub", 4.4, 34990),
        ("Croma", "SONY WH-1000XM5 Bluetooth Headphone with Mic (30 Hours Playback, Black)", 29990, 0, 4.3, 412, 2, 4.2, True, "Croma", 4.3, 34990),
        ("Reliance Digital", "Sony WH-1000XM5 Wireless Noise Cancelling Headphones, Black", 25990, 0, 3.6, 21, 6, 3.8, True, "Reliance Digital", 4.2, 34990),
        ("Tata CLiQ", "Sony WH-1000XM5 Wireless Headphones (Black)", 28490, 0, 4.2, 88, 4, 4.0, True, "Demo Lifestyle", 4.0, 34990),
        ("Vijay Sales", "Sony WH-1000XM5 Headphones Black", 26490, 0, None, 0, 5, 3.9, True, "Vijay Sales", 4.0, 34990),
        ("Amazon", "Replacement Ear Pads Cushions for Sony WH-1000XM5", 899, 0, 4.1, 760, 2, 4.4, True, "Demo Electronics", 4.5, None),
    ],
    "boAt Airdopes 141": [
        ("Amazon", "boAt Airdopes 141 TWS Earbuds with 42H Playtime, Low Latency Mode, ENx Tech (Bold Black)", 1099, 0, 4.0, 412560, 2, 4.4, True, "Demo Electronics", 4.5, 4490),
        ("Flipkart", "boAt Airdopes 141 with 42 Hours Playback, ENx Technology Bluetooth Headset (Bold Black, True Wireless)", 999, 0, 3.9, 298114, 4, 4.3, True, "Demo Mobile Hub", 4.4, 4490),
        ("JioMart", "boAt Airdopes 141 True Wireless Earbuds Bold Black", 1199, 0, 3.8, 1240, 3, 3.8, True, "Demo Retail", 3.9, 4490),
        ("Croma", "boAt Airdopes 141 TWS Earbuds (Bold Black)", 1299, 0, 4.1, 230, 1, 4.2, True, "Croma", 4.3, 4490),
        ("Myntra", "boAt Airdopes 141 Bold Black TWS Earbuds", 1149, 79, 4.2, 3412, 5, 4.1, True, "Demo Fashion", 4.3, 4490),
        ("Amazon", "Silicone Case Cover for boAt Airdopes 141", 249, 0, 3.9, 1830, 2, 4.4, True, "Demo Electronics", 4.5, None),
        ("Flipkart", "boAt Airdopes 141 Pro Bluetooth Headset (Black)", 1499, 0, 4.0, 12044, 4, 4.3, True, "Demo Mobile Hub", 4.4, None),
        ("Meesho", "boAt Airdopes 141 Wireless Earbuds Black", 949, 0, 3.6, 2870, 6, 3.8, True, "Demo Audio Point", 3.7, 4490),
    ],
    "Nike Revolution 7": [
        ("Myntra", "Nike Men Revolution 7 Running Shoes", 2996, 0, 4.3, 1820, 4, 4.3, True, "Demo Fashion", 4.3, 3695),
        ("Ajio", "NIKE Revolution 7 Lace-Up Running Shoes", 3196, 0, 4.1, 312, 5, 4.1, True, "Demo Trends", 4.1, 3695),
        ("Amazon", "Nike Mens Revolution 7 Running Shoe", 3295, 0, 4.2, 642, 2, 4.4, True, "Demo Electronics", 4.5, 3695),
        ("Flipkart", "NIKE Revolution 7 Running Shoes For Men (Black)", 3095, 0, 4.0, 1105, 4, 4.3, True, "Demo Mobile Hub", 4.4, 3695),
        ("Tata CLiQ", "Nike Revolution 7 Men's Running Shoes", 2846, 0, 4.2, 230, 4, 4.0, False, "Demo Lifestyle", 4.0, 3695),
        ("Meesho", "Nike Revolution 7 Running Shoes for Men", 2799, 0, 3.4, 41, 7, 3.8, True, "Demo Footwear", 3.2, 3695),
    ],
    "Prestige Iris 750W mixer grinder": [
        ("Amazon", "Prestige Iris 750 Watt Mixer Grinder with 3 Stainless Steel Jars and 1 Juicer Jar (White and Blue)", 3199, 0, 4.1, 58204, 2, 4.4, True, "Demo Electronics", 4.5, 6195),
        ("Flipkart", "Prestige IRIS 750 W Mixer Grinder (4 Jars, White, Blue)", 2999, 0, 4.2, 41876, 5, 4.3, True, "Demo Mobile Hub", 4.4, 6195),
        ("JioMart", "Prestige Iris 750 W Mixer Grinder 4 Jars", 2899, 49, 4.0, 2106, 4, 3.8, True, "Demo Retail", 3.9, 6195),
        ("Reliance Digital", "Prestige Iris 750W Mixer Grinder, 4 Jars", 3349, 0, 3.9, 166, 3, 4.1, True, "Reliance Digital", 4.2, 6195),
        ("Amazon", "Prestige Iris Plus 750 Watt Mixer Grinder", 3799, 0, 4.1, 21330, 2, 4.4, True, "Demo Electronics", 4.5, None),
        ("Meesho", "Prestige Iris 750 Watt Mixer Grinder 4 Jars", 2849, 0, 3.9, 1312, 6, 3.8, True, "Demo Kitchen World", 4.0, 6195),
    ],
}
# fmt: on

SUGGESTIONS = list(CATALOG)
_PRODUCT_OF_TITLE = {row[1]: product for product, rows in CATALOG.items() for row in rows}

MIN_SEARCH_RELEVANCE = 0.5


class DemoSource:
    name = "Demo catalog"

    def __init__(self, latency: float = 0.4):
        self.latency = latency  # pretend to be a network call so the UI shows progress

    async def search(self, query: str) -> list[Offer]:
        if self.latency:
            await asyncio.sleep(self.latency)
        return [
            Offer(
                store=store,
                title=title,
                price=price,
                shipping=shipping,
                rating=rating,
                review_count=reviews,
                delivery_days=days,
                store_rating=store_rating,
                seller=seller,
                seller_rating=seller_rating,
                mrp=mrp,
                courier=_STORE_TERMS[store][0],
                coupon=_STORE_TERMS[store][1],
                perks=_STORE_TERMS[store][2],
                in_stock=in_stock,
                url=store_search_url(store, product),
                source="demo",
            )
            for product, rows in CATALOG.items()
            for (
                store,
                title,
                price,
                shipping,
                rating,
                reviews,
                days,
                store_rating,
                in_stock,
                seller,
                seller_rating,
                mrp,
            ) in rows
            if relevance(query, title) >= MIN_SEARCH_RELEVANCE
        ]

    async def details(self, query: str, offers: list[Offer]) -> ProductDetails | None:
        """Sample details of the catalog product behind the best-ranked demo offer."""
        product = next(
            (
                _PRODUCT_OF_TITLE[o.title]
                for o in offers
                if o.source == "demo" and o.title in _PRODUCT_OF_TITLE
            ),
            None,
        )
        if product not in DETAILS:
            return None
        same = [o for o in offers if _PRODUCT_OF_TITLE.get(o.title) == product]
        details = merge(DETAILS[product], basic_details(same, self.name))
        if details.review_count and product in STAR_SHARE:
            counts = (round(details.review_count * share / 100) for share in STAR_SHARE[product])
            details = replace(details, rating_breakdown=tuple(zip((5, 4, 3, 2, 1), counts, strict=True)))
        return details
