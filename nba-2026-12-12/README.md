# Polymarket NBA markets, December 12, 2026

NBA markets from the 8 games of December 12, 2026 (US time): point spreads, totals and moneylines.

| | |
|---|---|
| Series | `nba-2026` |
| Markets | 439 |
| Order book and trade rows | 591,583 |
| Volume | $15.9M |
| Span | 2026-12-12 22:00 to 2026-12-13 05:45 UTC |
| Size | 24.0 MB |

## Outcomes

| Market | Volume | Settled |
|---|---|---|
| Warriors vs. Cavaliers | $2.4M | Warriors |
| Hawks vs. Trail Blazers | $2.2M | Hawks |
| Hornets vs. Wizards | $1.6M | Hornets |
| Magic vs. 76ers | $1.3M | Magic |
| Nuggets vs. Jazz | $1.3M | Nuggets |
| Bucks vs. Grizzlies | $681K | Grizzlies |
| Bucks vs. Grizzlies: O/U 226.5 | $327K | Over |
| Nuggets vs. Jazz: O/U 236.5 | $295K | Over |
| Warriors vs. Cavaliers: O/U 234.5 | $289K | Under |
| Hornets vs. Wizards: O/U 214.5 | $281K | Under |
| Bucks vs. Grizzlies: O/U 225.5 | $224K | Over |
| Hawks vs. Trail Blazers: Spread: Trail Blazers (-1.5) | $193K | Hawks |

All 439 markets and their outcomes are in `markets.csv`.

## Files

- `history-<market>-compact.parquet`: one file per market with every order book snapshot, price level change and trade (columns in the [root README](../README.md#data-format)).
- `markets.csv`: question, outcomes, winning outcome, open, close and settlement times, volume, per market.
- `snapshots.csv`: best bid, best ask, midpoint, spread and depth per stored order book, sampled every 5 minutes per market.

## Load in Python

```python
import polymarket_historical_data as phd  # pip install polymarket-historical-data

markets = phd.sample_markets("nba-2026-12-12")
events = phd.sample_history("nba-2026-12-12", "0065230c-24e2-53cf-ade7-eae31a86ab0e")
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
with open("nba-2026-12-12/markets.csv") as f:
    rows = sorted(csv.DictReader(f), key=lambda r: -float(r["volume_usd"]))
    ids = [r["market_id"] for r in rows[:100]]  # the 100 largest markets
result = sdk.backtest(OpeningFader(), ids, initial_cash=10_000, data_dir="nba-2026-12-12")
print(result.summary())
```

The full archive, through today: [marketlens.trade](https://marketlens.trade/polymarket-historical-data?utm_source=github&utm_medium=repo&utm_campaign=polymarket-historical-data).
