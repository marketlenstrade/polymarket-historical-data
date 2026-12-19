"""Polymarket historical data in Python: order books, trades and prices.

Sample datasets load with no API key. Any other market loads with a free
Marketlens API key (set ``MARKETLENS_API_KEY``), from https://marketlens.trade.

    import polymarket_historical_data as phd

    phd.samples()                                   # no key
    markets = phd.sample_markets("ufc-330-2026-08-16")
    events = phd.sample_history("ufc-330-2026-08-16", markets.market_id[0])
    phd.book_at(events, "2026-08-16T01:00:00Z")

    markets = phd.markets("btc-up-or-down-5m", after="2026-12-01", before="2026-12-02")
    events = phd.history(markets.market_id[0])      # free key
"""

from __future__ import annotations

import json
import numbers
import os
import urllib.request
from datetime import datetime, timezone
from importlib import resources
from pathlib import Path
from typing import Any, Iterable

import pandas as pd

__version__ = "0.1.2"
__all__ = [
    "samples", "sample_markets", "sample_snapshots", "sample_history",
    "markets", "history", "trades", "order_book", "download", "book_at",
]

REPO_RAW = "https://raw.githubusercontent.com/marketlenstrade/polymarket-historical-data/main"
SIGNUP = "https://marketlens.trade/?signin=1&utm_source=pypi&utm_medium=package&utm_campaign=polymarket-historical-data"
CACHE = Path(os.environ.get("PHD_CACHE", Path.home() / ".cache" / "polymarket-historical-data"))


# --- sample datasets, no key ----------------------------------------------------

_INDEX: list[dict] | None = None


def _sample_index() -> list[dict]:
    """The sample list from the repository, so new samples need no release;
    the copy bundled with the package when offline."""
    global _INDEX
    if _INDEX is None:
        bundled = json.loads(resources.files(__package__).joinpath("samples.json").read_text())
        try:
            req = urllib.request.Request(f"{REPO_RAW}/src/polymarket_historical_data/samples.json",
                                         headers={"User-Agent": _user_agent()})
            with urllib.request.urlopen(req, timeout=5) as r:
                remote = json.loads(r.read())
        except Exception:
            remote = []
        names = {s["name"] for s in remote}
        _INDEX = remote + [s for s in bundled if s["name"] not in names]
    return _INDEX


def samples() -> pd.DataFrame:
    """The free sample datasets: one row per event folder, no API key needed."""
    return pd.DataFrame(_sample_index())


def _fetch(path: str) -> Path:
    dest = CACHE / "samples" / path
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_suffix(dest.suffix + ".part")
        req = urllib.request.Request(f"{REPO_RAW}/{path}", headers={"User-Agent": _user_agent()})
        with urllib.request.urlopen(req, timeout=60) as r, open(tmp, "wb") as f:
            while chunk := r.read(1 << 20):
                f.write(chunk)
        tmp.replace(dest)
    return dest


def _check_sample(name: str) -> None:
    names = [s["name"] for s in _sample_index()]
    if name not in names:
        raise ValueError(f"unknown sample {name!r}; one of: {', '.join(names)}")


def sample_markets(name: str) -> pd.DataFrame:
    """Markets in a sample: question, outcomes, winner, times, volume. No key."""
    _check_sample(name)
    return pd.read_csv(_fetch(f"{name}/markets.csv"))


def sample_snapshots(name: str) -> pd.DataFrame:
    """Top of book per stored snapshot (best bid and ask, spread, depth). No key."""
    _check_sample(name)
    return pd.read_csv(_fetch(f"{name}/snapshots.csv"))


def sample_history(name: str, market_id: str) -> pd.DataFrame:
    """One market's order book and trade events from a sample. No key.

    Columns: event_type (snapshot, delta, trade), t (epoch ms), price, size,
    side, trade_id, is_reseed, bids, asks. Rebuild the book with book_at().
    """
    _check_sample(name)
    return _read_history(_fetch(f"{name}/history-{market_id}-compact.parquet"))


# --- any market, free key -------------------------------------------------------

def _user_agent() -> str:
    try:
        from marketlens._constants import VERSION as sdk
    except Exception:
        sdk = "unknown"
    return f"polymarket-historical-data/{__version__} marketlens-python/{sdk}"


def _client(api_key: str | None = None):
    from marketlens import MarketLens
    from marketlens.exceptions import AuthenticationError

    try:
        client = MarketLens(api_key=api_key)
    except AuthenticationError:
        raise RuntimeError(
            "No API key. Set MARKETLENS_API_KEY to a free key from "
            f"{SIGNUP} (sign in, then copy the key). "
            "The sample datasets need no key: phd.samples()."
        ) from None
    http = getattr(getattr(client, "_http", None), "_client", None)
    if http is not None:
        http.headers["User-Agent"] = _user_agent()
    return client


def _ms(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, numbers.Real):
        return int(value)
    if isinstance(value, datetime):
        dt = value if value.tzinfo else value.replace(tzinfo=timezone.utc)
        return int(dt.timestamp() * 1000)
    ts = pd.Timestamp(value)
    return int((ts.tz_localize("UTC") if ts.tzinfo is None else ts).timestamp() * 1000)


def _read_history(path: Path) -> pd.DataFrame:
    df = pd.read_parquet(path)
    return df.sort_values("t", kind="stable").reset_index(drop=True)


def markets(series: str, *, after: Any = None, before: Any = None,
            api_key: str | None = None) -> pd.DataFrame:
    """Markets of a series (a slug like "btc-up-or-down-5m", "nba", "nyc-daily-weather").

    Pass after and before (ISO string, datetime or epoch ms) to take the markets
    that open inside that window. Each row carries data_start and data_end, the
    span with recorded order books.
    """
    from marketlens.helpers.convert import models_to_dataframe

    client = _client(api_key)
    if after is not None or before is not None:
        items = list(client.series.walk(series, after=_ms(after), before=_ms(before)))
    else:
        items = client.series.markets(series).to_list()
    df = models_to_dataframe(items)
    if "id" in df.columns:
        df = df.rename(columns={"id": "market_id"})
    for col in ("open_time", "close_time", "resolved_at", "platform_resolved_at", "data_start", "data_end"):
        if col in df.columns and pd.api.types.is_numeric_dtype(df[col]):
            df[col] = pd.to_datetime(df[col], unit="ms", utc=True)
    return df.reset_index(drop=df.index.name is None)


def history(market_id: str, *, full: bool = False, api_key: str | None = None) -> pd.DataFrame:
    """Every order book event and trade of one market, in the sample format.

    market_id is a Marketlens market id or the Polymarket condition id. The
    default is the compact variant (book exact at every trade and snapshot);
    full=True keeps every price level change between trades. Files are cached.
    Raises ExportNotReadyError for a market that is still open: use
    order_book() and trades() for those.
    """
    client = _client(api_key)
    if market_id.startswith("0x"):
        market_id = client.markets.get(market_id).id
    folder = CACHE / "markets"
    client.exports.download(market_id, data_dir=folder, progress=False, coalesce=not full)
    suffix = "" if full else "-compact"
    return _read_history(folder / f"history-{market_id}{suffix}.parquet")


def trades(market_id: str, *, after: Any = None, before: Any = None,
           api_key: str | None = None) -> pd.DataFrame:
    """Executed trades of one market (price, size, side, time)."""
    params = {k: _ms(v) for k, v in (("after", after), ("before", before)) if v is not None}
    return _client(api_key).markets.trades(market_id, **params).to_dataframe()


def order_book(market_id: str, at: Any = None, *, api_key: str | None = None) -> pd.DataFrame:
    """The L2 order book of one market at a point in time (latest when at is None).

    One row per price level: side (bid or ask), price, size, best first.
    """
    book = _client(api_key).orderbook.get(market_id, at=_ms(at))
    rows = [("bid", lv.price, lv.size) for lv in book.bids] + [("ask", lv.price, lv.size) for lv in book.asks]
    df = pd.DataFrame(rows, columns=["side", "price", "size"]).astype({"price": float, "size": float})
    df.attrs["as_of"] = getattr(book, "as_of", None)
    return df


def download(target: str | Iterable[str], *, after: Any = None, before: Any = None,
             out: str | Path = "polymarket-data", full: bool = False,
             api_key: str | None = None) -> Path:
    """Download Parquet files: a series slug with a window, or market ids.

    Writes one history-<market>.parquet per market (the sample format) and
    returns the folder, which also replays in marketlens backtests:
    MarketLens().backtest(strategy, ids, data_dir=folder).
    """
    client = _client(api_key)
    out = Path(out)
    if isinstance(target, str) and not _looks_like_id(target):
        if after is None or before is None:
            raise ValueError("a series download needs both after and before")
        client.exports.download_series(target, after=_ms(after), before=_ms(before),
                                       data_dir=out, coalesce=not full, progress=False)
        return out
    for market_id in ([target] if isinstance(target, str) else list(target)):
        client.exports.download(market_id, data_dir=out, coalesce=not full, progress=False)
    return out


def _looks_like_id(value: str) -> bool:
    return value.startswith("0x") or (len(value) == 36 and value.count("-") == 4)


# --- book reconstruction --------------------------------------------------------

def book_at(events: pd.DataFrame, at: Any) -> pd.DataFrame:
    """Rebuild the L2 book at a time from history events (sample or API).

    Takes the last snapshot at or before `at` and applies the level changes
    that follow it. Returns one row per level: side, price, size, best first.
    """
    t = _ms(at)
    upto = events[events["t"] <= t]
    snaps = upto[upto["event_type"] == "snapshot"]
    if snaps.empty:
        raise ValueError("no book recorded at or before this time")
    snap = snaps.iloc[-1]
    bids = {float(lv["price"]): float(lv["size"]) for lv in json.loads(snap["bids"] or "[]")}
    asks = {float(lv["price"]): float(lv["size"]) for lv in json.loads(snap["asks"] or "[]")}
    after_snap = upto.loc[snap.name + 1:]
    for d in after_snap[after_snap["event_type"] == "delta"].itertuples():
        levels = bids if d.side == "BUY" else asks
        if d.size == 0:
            levels.pop(float(d.price), None)
        else:
            levels[float(d.price)] = float(d.size)
    rows = [("bid", p, s) for p, s in sorted(bids.items(), reverse=True)]
    rows += [("ask", p, s) for p, s in sorted(asks.items())]
    return pd.DataFrame(rows, columns=["side", "price", "size"])
