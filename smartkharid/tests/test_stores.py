"""Parsing of `stores`, using the example reply in SerpApi's own documentation."""

from datetime import date

import pytest

from smartkharid.models import Offer
from smartkharid.service import merge_offers
from smartkharid.sources.serpapi import parse_delivery, parse_product_results, parse_stores, split_seller

# Shortened from https://serpapi.com/google-immersive-product-api ("JSON example")
DOCS = {
    "thumbnails": ["https://encrypted-tbn2.gstatic.com/shopping?q=tbn:A"],
    "title": "LG Class G4 Series OLED evo 4K Smart TV",
    "brand": "LG",
    "reviews": 3551,
    "rating": 4.8,
    "stores": [
        {
            "name": "LG Electronics",
            "link": "https://www.lg.com/us/tvs/lg-oled55g4sub-oled-4k-tv",
            "title": 'LG 55" Class OLED evo G4 4K Smart TV 2024 - OLED55G4SUB',
            "rating": 3,
            "reviews": 87,
            "payment_methods": "PayPal, Google Pay, Affirm accepted",
            "details_and_offers": ["In stock online", "$4 delivery", "15-day returns"],
            "discount": "15% off",
            "price": "$2,199.99",
            "extracted_price": 2199.99,
            "original_price": "$2,599.00",
            "extracted_original_price": 2599,
            "shipping": "+ $4.00",
            "shipping_extracted": 4,
        },
        {
            "name": "Amazon.com - Seller",
            "link": "https://www.amazon.com/LG-55-Inch",
            "title": "LG 55-Inch Class OLED evo G4 Series Smart TV",
            "details_and_offers": ["In stock online", "Free delivery"],
            "price": "$2,196.99",
            "extracted_price": 2196.99,
            "shipping": "Free",
        },
        {"name": "Carrier", "price": "$30/mo", "extracted_price": 30, "monthly_payment_duration": 24},
        {"name": "No price"},
        "junk",
    ],
    "about_the_product": {
        "description": "Bring the movie theatre experience into your home.",
        "features": [{"title": "Brand", "value": "LG"}, {"title": "Resolution", "value": "3840 x 2160"}],
    },
    "ratings": [{"stars": 1, "amount": 89}, {"stars": 5, "amount": 3166}],
    "user_reviews": [
        {"title": "Upgrade", "text": "Bright.", "user_name": "Sam", "source": "LG", "rating": 5}
    ],
}


def test_documented_reply_is_understood():
    lg, amazon = parse_stores(DOCS)  # instalment plans and entries without a price are skipped
    assert (lg.store, lg.price, lg.shipping, lg.total_price, lg.currency) == (
        "LG Electronics", 2199.99, 4, 2203.99, "USD",
    )  # fmt: skip
    assert lg.discount_percent == 15 and lg.perks == ("15-day returns",) and lg.delivery_days is None
    assert (amazon.store, amazon.seller) == ("Amazon.com", "Third-party seller")

    details = parse_product_results(DOCS)
    assert details.specs[0].rows == (("Brand", "LG"), ("Resolution", "3840 x 2160"))
    assert details.rating_breakdown == ((5, 3166), (1, 89))
    assert details.reviews[0].author == "Sam" and details.reviews[0].source == "LG"


@pytest.mark.parametrize(
    "name, expected",
    [
        ("eBay - sarahcell", ("eBay", "sarahcell")),
        ("Walmart - Kiss Electronics Inc", ("Walmart", "Kiss Electronics Inc")),
        ("Croma & more", ("Croma", "")),
        ("", ("Unknown store", "")),
    ],
)
def test_split_seller(name, expected):
    assert split_seller(name) == expected


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Free next-day delivery 14-day returns", (0.0, 1)),
        ("Free delivery 7 days replacement", (0.0, None)),  # not a 7-day delivery
        ("Get it today ($10)", (10.0, 0)),
        ("Get it by Wed (Free)", (0.0, 4)),
    ],
)
def test_delivery_texts_from_the_docs(text, expected):
    assert parse_delivery(text, today=date(2026, 12, 26)) == expected  # a Saturday


def test_merge_enriches_the_same_listing_and_adds_new_stores():
    found = [Offer("Flipkart", "W", 1000, "https://google", delivery_days=3, details_token="T")]
    more = (
        Offer("flipkart", "W", 1001, "https://flipkart/direct", mrp=1500, coupon="Coupon X", delivery_days=9),
        Offer("Flipkart", "W", 1200, "https://flipkart/other", seller="Other"),
        Offer("Croma", "W", 1100, "https://croma"),
    )
    merged = merge_offers(found, more)
    assert [(o.store, o.price) for o in merged] == [("Flipkart", 1000), ("Flipkart", 1200), ("Croma", 1100)]
    first = merged[0]
    assert first.url == "https://flipkart/direct" and first.mrp == 1500 and first.coupon == "Coupon X"
    assert first.delivery_days == 3 and first.details_token == "T"  # what was known is kept
    assert len(found) == 1 and found[0].mrp is None  # input untouched
