# Polymarket Historical Data

Polymarket historical data in Python: L2 order books with every price change, trades, prices and outcomes, as pandas DataFrames or Parquet files. The free sample datasets in this repository load with no API key; any other market loads with a free [Marketlens](https://marketlens.trade/polymarket-historical-data?utm_source=github&utm_medium=repo&utm_campaign=polymarket-historical-data) key.

```bash
pip install polymarket-historical-data
```

Polymarket's API returns the order book as it is now, not as it was. Marketlens records it as it changes: a full L2 snapshot about every 60 seconds plus every price change between them at millisecond resolution, with every trade and the resolved outcome. Crypto up or down markets and equities are covered since March 2026, sports since June, weather since July, esports and politics since August.

## Quickstart, no API key

```python
import polymarket_historical_data as phd

phd.samples()  # 10 samples, 3,100 markets: crypto, sports, esports, weather, equities
markets = phd.sample_markets("bitcoin-5m-2026-12-12")  # every BTC 5 minute window of the day
window = markets[markets.open_time == "2026-12-12T15:00:00Z"].iloc[0]
events = phd.sample_history("bitcoin-5m-2026-12-12", window.market_id)
trades = events[events.event_type == "trade"]
book = phd.book_at(events, "2026-12-12T15:02:30Z")  # the L2 book at any moment
```

## Any market, free API key

Sign in at [marketlens.trade](https://marketlens.trade/?signin=1&utm_source=github&utm_medium=repo&utm_campaign=polymarket-historical-data) to get a free key and export it as `MARKETLENS_API_KEY`. A free key reads every market open in the last 7 days, with 2M data rows once; Pro reads the full archive for $39/mo; Archive is $149 once for 10B data rows that never expire, no subscription.

```python
from datetime import datetime, timedelta, timezone
import polymarket_historical_data as phd

start = datetime.now(timezone.utc) - timedelta(days=1)
markets = phd.markets("btc-up-or-down-5m", after=start, before=start + timedelta(hours=1))
market_id = markets.market_id[0]  # a Polymarket condition id works too

events = phd.history(market_id)  # every book change and trade
book = phd.order_book(market_id, at=start + timedelta(minutes=2))
trades = phd.trades(market_id)
phd.download("btc-up-or-down-5m", after=start, before=start + timedelta(minutes=15), out="data")
```

Series names come from Polymarket's own: `btc-up-or-down-5m`, `eth-up-or-down-15m`, `nba-2026`, `nfl-2026`, `mlb`, `counter-strike`, `nyc-daily-weather`, `fomc`. [`archive-index.csv`](https://github.com/marketlenstrade/polymarket-historical-data/blob/main/archive-index.csv) lists all 1,412.

From the shell:

```bash
polymarket-historical-data samples
polymarket-historical-data markets btc-up-or-down-5m --after 2026-12-18 --before 2026-12-19 > markets.csv
polymarket-historical-data download btc-up-or-down-5m --after 2026-12-18T12:00 --before 2026-12-18T13:00 --out data
```

## Sample datasets

| Sample | Series | Date | Markets | Rows | Size |
|---|---|---|---|---|---|
| [Polymarket Bitcoin up or down 5 minute markets, December 12, 2026](https://github.com/marketlenstrade/polymarket-historical-data/tree/main/bitcoin-5m-2026-12-12) | btc-up-or-down-5m | 2026-12-12 | 285 | 6,271,191 | 61.3 MB |
| [Polymarket daily temperature markets in 9 cities, December 12 and 13, 2026](https://github.com/marketlenstrade/polymarket-historical-data/tree/main/weather-12-cities-2026-12-13) | hong-kong-daily-weather, tokyo-daily-weather, wellington-daily-weather, london-daily-weather, nyc-daily-weather, shanghai-daily-weather, los-angeles-daily-weather, seoul-daily-weather, sao-paulo-daily-weather | 2026-12-13 | 98 | 564,349 | 72.1 MB |
| [Polymarket NBA markets, December 12, 2026](https://github.com/marketlenstrade/polymarket-historical-data/tree/main/nba-2026-12-12) | nba-2026 | 2026-12-12 | 439 | 591,583 | 24.0 MB |
| [Polymarket Bitcoin up or down 5 minute, 15 minute and hourly markets, June 15, 2026](https://github.com/marketlenstrade/polymarket-historical-data/tree/main/bitcoin-5m-15m-hourly-2026-06-15) | btc-up-or-down-5m, btc-up-or-down-15m, btc-up-or-down-hourly | 2026-06-15 | 408 | 12,641,833 | 111.2 MB |
| [Polymarket MLB markets, July 5, 2026](https://github.com/marketlenstrade/polymarket-historical-data/tree/main/mlb-2026-07-05) | mlb | 2026-07-05 | 814 | 994,332 | 19.7 MB |
| [Polymarket World Cup final markets, July 19, 2026](https://github.com/marketlenstrade/polymarket-historical-data/tree/main/world-cup-final-2026-07-19) | soccer-fifwc | 2026-07-19 | 558 | 1,813,340 | 35.6 MB |
| [Polymarket UFC 330 markets, August 15, 2026](https://github.com/marketlenstrade/polymarket-historical-data/tree/main/ufc-330-2026-08-16) | ufc | 2026-08-16 | 69 | 118,566 | 5.2 MB |
| [Polymarket Counter-Strike markets, September 10, 2026](https://github.com/marketlenstrade/polymarket-historical-data/tree/main/counter-strike-2026-09-10) | counter-strike | 2026-09-10 | 385 | 1,278,333 | 26.3 MB |
| [Polymarket NYC daily temperature markets, July 16 to 18, 2026](https://github.com/marketlenstrade/polymarket-historical-data/tree/main/nyc-weather-2026-07-16) | nyc-daily-weather | 2026-07-16 | 33 | 319,831 | 22.4 MB |
| [Polymarket Apple weekly price markets, week of June 12, 2026](https://github.com/marketlenstrade/polymarket-historical-data/tree/main/apple-weekly-2026-06-12) | aapl-neg-risk-weekly | 2026-06-12 | 11 | 151,639 | 10.9 MB |

Each folder holds one day or one event of markets, every market from its first recorded order book to settlement, 24.7 million rows in total. Clone them all with `git clone --depth 1 https://github.com/marketlenstrade/polymarket-historical-data.git`, or read single files from `https://raw.githubusercontent.com/marketlenstrade/polymarket-historical-data/main/<folder>/<file>`. The [download guide](https://marketlensdata.com/bulk-download) shows how to load a whole folder into one table.

## Data format

Each `history-<market>-compact.parquet` file, and each `history()` result, holds one market's events on a single time base:

| Column | Type | Meaning |
|---|---|---|
| `event_type` | string | `snapshot` (full book), `delta` (one price level changed), `trade` |
| `t` | int64 | Milliseconds since the epoch, UTC |
| `price`, `size` | float64 | The level that changed or the fill; `size` 0 removes a level |
| `side` | string | `BUY` (bid side) or `SELL` (ask side) |
| `trade_id` | string | Trades only |
| `is_reseed` | bool | Snapshot taken after a reconnect |
| `bids`, `asks` | string | JSON list of `{"price", "size"}` levels, best first, snapshots only |

Each file is the book of the market's first outcome (Up for the up or down markets, the first entry of `outcomes` in `markets.csv`); updates on the second outcome's token are mirrored in at one minus the price with the side flipped. Deltas and trades carry the exchange's timestamp, snapshots the time we captured the book. Polymarket's feed does not report every level removal, so a replay can hold a level that is already gone until the next snapshot, about every 60 seconds: every snapshot is a full book that replaces the state, and when the book crosses, the side updated last is the current one.

`book_at()` rebuilds the book from the last snapshot at or before a time plus the level changes after it. The compact variant is exact at every trade and every snapshot and folds level changes between trades together; `history(market_id, full=True)` keeps every change. Every sample folder also has `markets.csv` (question, outcomes, winning outcome, times, volume) and `snapshots.csv` (best bid, best ask, midpoint, spread and depth per stored book). Crypto folders carry `reference-BTC.parquet`, the Binance trade tape over the same span.

## Backtesting

A sample folder in a clone of this repository, or the folder `download()` writes, replays tick by tick in the [Marketlens SDK](https://github.com/marketlenstrade/marketlens-python) backtest engine, with simulated fills, queue position, latency and fees:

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
with open("weather-12-cities-2026-12-13/markets.csv") as f:
    rows = sorted(csv.DictReader(f), key=lambda r: -float(r["volume_usd"]))
    ids = [r["market_id"] for r in rows[:100]]  # the 100 largest markets
result = sdk.backtest(OpeningFader(), ids, initial_cash=10_000, data_dir="weather-12-cities-2026-12-13")
print(result.summary())
```

## FAQ

**Does Polymarket provide historical order book data?** No. The Gamma and CLOB APIs return live markets and the current book, and the prices history endpoint returns a sampled price line. Order book history exists only where someone recorded it while the market was live.

**Is the data available as CSV?** The sample folders carry `markets.csv` and `snapshots.csv`. Every result is a pandas DataFrame, so `.to_csv()` writes any of it.

**What does it cost?** The samples are free with no key. A free key reads every market open in the last 7 days with 2M data rows once. Pro reads the full archive for $39/mo; Archive is $149 once for 10B data rows that never expire, no subscription.

## License

Code is MIT ([`LICENSE-CODE`](https://github.com/marketlenstrade/polymarket-historical-data/blob/main/LICENSE-CODE)). Data is released under CC BY 4.0 ([`LICENSE`](https://github.com/marketlenstrade/polymarket-historical-data/blob/main/LICENSE)); attribute as "Marketlens, https://marketlens.trade". Citation details are in [`CITATION.cff`](https://github.com/marketlenstrade/polymarket-historical-data/blob/main/CITATION.cff). The samples are built with `tools/build.py` from `targets.json` using SDK 1.8.15.
