from smartkharid import Weights, compare
from smartkharid.models import Offer
from smartkharid.report import courier_text, share_text, table_rows
from smartkharid.scoring import BADGE_TRUSTED, sort_offers

OFFERS = [
    Offer(
        "Flipkart", "Widget 5000", 1000, "https://f", rating=4.5, review_count=900, delivery_days=4,
        seller="A", seller_rating=4.1, mrp=1250,
    ),
    Offer(
        "Amazon.in", "Widget 5000", 1050, "https://a", rating=4.2, review_count=800, delivery_days=1,
        seller="B", seller_rating=4.8,
    ),
    Offer("Corner Shop", "Widget 5000", 990, "https://c", in_stock=False),
]  # fmt: skip


def _compare():
    return compare("widget 5000", OFFERS, Weights())


def _row(label):
    c = _compare()
    row = next(r for r in table_rows(c.ranked) if r.label == label)
    return dict(zip([s.offer.store for s in c.ranked], row.cells, strict=True)), {
        c.ranked[i].offer.store for i in row.best
    }


def test_courier_is_never_presented_as_fact_when_guessed():
    assert courier_text(Offer("Meesho", "x", 1, "u", courier="Delhivery")) == "Delhivery"
    assert courier_text(Offer("Meesho", "x", 1, "u")) == "Usually Valmo"
    assert courier_text(Offer("Amazon.in", "x", 1, "u")).startswith("Usually Amazon")
    assert courier_text(Offer("Corner Shop", "x", 1, "u")) == "Not shown"


def test_table_shows_every_platform_and_marks_best_values():
    cells, best = _row("Total price")
    assert cells == {"Flipkart": "₹1,000", "Amazon.in": "₹1,050", "Corner Shop": "₹990"}
    assert best == {"Flipkart"}  # the cheaper shop is out of stock
    assert _row("Delivery time") == (
        {"Flipkart": "4 days", "Amazon.in": "Tomorrow", "Corner Shop": "Not shown"},
        {"Amazon.in"},
    )
    assert _row("Seller rating")[1] == {"Amazon.in"}
    assert _row("MRP")[0]["Flipkart"] == "₹1,250 (20% off)"


def test_sorting_keeps_out_of_stock_and_unknown_last():
    ranked = _compare().ranked
    order = {by: [s.offer.store for s in sort_offers(ranked, by)] for by in ("price", "delivery", "seller")}
    assert order["price"] == ["Flipkart", "Amazon.in", "Corner Shop"]
    assert order["delivery"] == order["seller"] == ["Amazon.in", "Flipkart", "Corner Shop"]
    assert sort_offers(ranked, "best") == ranked


def test_best_seller_badge():
    badges = {s.offer.store: s.badges for s in _compare().ranked}
    assert BADGE_TRUSTED in badges["Amazon.in"] and BADGE_TRUSTED not in badges["Flipkart"]


def test_share_text_flags_sample_prices():
    text = share_text(_compare(), sample=True)
    assert "not real" in text and "Corner Shop: ₹990, out of stock" in text
    assert "not real" not in share_text(_compare())
