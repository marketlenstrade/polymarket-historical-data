import json

import pandas as pd
import pytest

import polymarket_historical_data as phd


def _events():
    snap = {"event_type": "snapshot", "t": 1000, "price": None, "size": None, "side": None,
            "bids": json.dumps([{"price": "0.50", "size": "10"}, {"price": "0.49", "size": "5"}]),
            "asks": json.dumps([{"price": "0.52", "size": "7"}])}
    rows = [
        snap,
        {"event_type": "delta", "t": 1500, "price": 0.51, "size": 3.0, "side": "BUY"},
        {"event_type": "delta", "t": 1600, "price": 0.52, "size": 0.0, "side": "SELL"},
        {"event_type": "delta", "t": 1600, "price": 0.53, "size": 4.0, "side": "SELL"},
        {"event_type": "trade", "t": 1700, "price": 0.53, "size": 1.0, "side": "BUY"},
        {"event_type": "delta", "t": 2000, "price": 0.50, "size": 0.0, "side": "BUY"},
    ]
    return pd.DataFrame(rows)


def test_book_at_applies_deltas_after_the_snapshot():
    book = phd.book_at(_events(), 1700)
    assert book[book.side == "bid"].price.tolist() == [0.51, 0.50, 0.49]
    assert book[book.side == "ask"].to_dict("records") == [{"side": "ask", "price": 0.53, "size": 4.0}]


def test_book_at_ignores_later_events_and_needs_a_snapshot():
    assert phd.book_at(_events(), 1000)[lambda b: b.side == "bid"].price.tolist() == [0.50, 0.49]
    with pytest.raises(ValueError):
        phd.book_at(_events(), 999)


def test_timestamps_coerce_to_epoch_ms():
    assert phd._ms("2026-12-01") == phd._ms("2026-12-01T00:00:00Z") == 1796083200000
    assert phd._ms(pd.Series([1796083200000]).iloc[0]) == 1796083200000


def test_samples_index_is_bundled():
    s = phd.samples()
    assert {"name", "title", "series", "markets", "rows"} <= set(s.columns)
    assert len(s) >= 1
    with pytest.raises(ValueError):
        phd.sample_markets("no-such-sample")
