from smartkharid.watchlist import MAX_HISTORY, WatchItem, dumps, find, loads


def test_price_drop_and_target():
    item = WatchItem("iPhone 15", "serpapi", target=58000)
    assert item.status() == "No price recorded yet"
    item.record("2026-12-01", 61000, "Amazon")
    assert item.status() == "₹3,000 above your target of ₹58,000"
    item.record("2026-12-05", 60000, "Flipkart")
    assert item.change == -1000 and item.status() == "₹1,000 cheaper than last time"
    item.record("2026-12-09", 57999, "Meesho")
    assert item.target_hit and item.status().startswith("Target reached!")
    assert (item.price, item.store, item.lowest) == (57999, "Meesho", 57999)


def test_same_day_keeps_latest_check_and_history_is_capped():
    item = WatchItem("x", "demo")
    item.record("2026-12-01", 100, "A")
    item.record("2026-12-01", 90, "B")
    assert item.history == [("2026-12-01", 90, "B")]
    for i in range(MAX_HISTORY + 5):
        item.record(f"day-{i}", i, "A")
    assert len(item.history) == MAX_HISTORY


def test_round_trip_and_mode_separation():
    item = WatchItem("iPhone 15", "demo", target=100.0, history=[("2026-12-01", 100.0, "A")])
    assert loads(dumps([item])) == [item]
    assert find([item], " IPHONE 15 ", "demo") is item
    assert find([item], "iPhone 15", "serpapi") is None  # sample and live prices never mix


def test_damaged_storage_is_ignored():
    assert loads(None) == loads("not json") == loads("{}") == []
    good = dumps([WatchItem("x", "demo")])[1:-1]
    assert [
        i.query
        for i in loads(f'[{good}, {{"query": "y"}}, 5, {{"query": "z", "source": "demo", "history": [1]}}]')
    ] == ["x"]
