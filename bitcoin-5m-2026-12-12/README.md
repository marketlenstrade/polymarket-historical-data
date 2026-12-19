# Polymarket Bitcoin up or down 5 minute markets, December 12, 2026

Every Bitcoin up or down 5 minute market of December 12, 2026 (UTC), with the Binance BTC trade tape of the day in reference-BTC.parquet.

| | |
|---|---|
| Series | `btc-up-or-down-5m` |
| Markets | 285 |
| Order book and trade rows | 6,271,191 |
| Binance BTC trades | 837,472 |
| Volume | $12.8M |
| Span | 2026-12-12 00:00 to 2026-12-13 00:00 UTC |
| Size | 61.3 MB |

## Outcomes

| Market | Volume | Settled |
|---|---|---|
| Bitcoin Up or Down - December 12, 11:55AM-12:00PM ET | $159K | Down |
| Bitcoin Up or Down - December 12, 2:10PM-2:15PM ET | $126K | Up |
| Bitcoin Up or Down - December 12, 3:35PM-3:40PM ET | $126K | Down |
| Bitcoin Up or Down - December 12, 12:05PM-12:10PM ET | $125K | Down |
| Bitcoin Up or Down - December 12, 3:45PM-3:50PM ET | $115K | Up |
| Bitcoin Up or Down - December 12, 2:55PM-3:00PM ET | $111K | Down |
| Bitcoin Up or Down - December 12, 1:00PM-1:05PM ET | $107K | Down |
| Bitcoin Up or Down - December 12, 6:00PM-6:05PM ET | $103K | Down |
| Bitcoin Up or Down - December 12, 9:15AM-9:20AM ET | $100K | Up |
| Bitcoin Up or Down - December 12, 12:00PM-12:05PM ET | $100K | Down |
| Bitcoin Up or Down - December 12, 9:20AM-9:25AM ET | $93K | Up |
| Bitcoin Up or Down - December 12, 2:20AM-2:25AM ET | $91K | Down |

All 285 markets and their outcomes are in `markets.csv` (Up 154, Down 131).

## Files

- `history-<market>-compact.parquet`: one file per market with every order book snapshot, price level change and trade (columns in the [root README](../README.md#data-format)).
- `reference-BTC.parquet`: Binance BTC trades over the same span, read by `ctx.reference_price()` in a replay.
- `markets.csv`: question, outcomes, winning outcome, open, close and settlement times, volume, per market.
- `snapshots.csv`: best bid, best ask, midpoint, spread and depth per stored order book.

## Load in Python

```python
import polymarket_historical_data as phd  # pip install polymarket-historical-data

markets = phd.sample_markets("bitcoin-5m-2026-12-12")
events = phd.sample_history("bitcoin-5m-2026-12-12", "015e66d2-2383-57bb-9a6c-fd2d0c576b91")
trades = events[events.event_type == "trade"]
book = phd.book_at(events, trades.t.iloc[len(trades) // 2])  # the L2 book at the median trade
```

The files also open directly with pandas, DuckDB or Polars.

## Backtest

```python
import csv
from marketlens import MarketLens
from marketlens.backtest import Strategy

class OpeningFader(Strategy):
    def on_market_start(self, ctx, market, book):
        self._entered = False

    def on_book(self, ctx, market, book):
        if self._entered:
            return
        if book.midpoint < 0.50:
            ctx.buy_yes(size=200)
        else:
            ctx.buy_no(size=200)
        self._entered = True

sdk = MarketLens()  # reads MARKETLENS_API_KEY, a free key is enough
with open("bitcoin-5m-2026-12-12/markets.csv") as f:
    rows = sorted(csv.DictReader(f), key=lambda r: -float(r["volume_usd"]))
    ids = [r["market_id"] for r in rows[:100]]  # the 100 largest markets
result = sdk.backtest(OpeningFader(), ids, initial_cash=10_000, data_dir="bitcoin-5m-2026-12-12")
print(result.summary())
```

The full archive, through today: [marketlens.trade](https://marketlens.trade/polymarket-historical-data?utm_source=github&utm_medium=repo&utm_campaign=polymarket-historical-data).
