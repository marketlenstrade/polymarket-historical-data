# Polymarket daily temperature markets in 9 cities, December 12 and 13, 2026

The daily high temperature markets of 9 of the most requested cities that settled on December 13, 2026: London, New York, Los Angeles, Sao Paulo and Hong Kong for December 12, Tokyo, Seoul, Shanghai and Wellington for December 13, one market per temperature band. Madrid, Paris and Munich were left out because their recorded books have gaps that day.

| | |
|---|---|
| Series | `hong-kong-daily-weather`, `tokyo-daily-weather`, `wellington-daily-weather`, `london-daily-weather`, `nyc-daily-weather`, `shanghai-daily-weather`, `los-angeles-daily-weather`, `seoul-daily-weather`, `sao-paulo-daily-weather` |
| Markets | 98 |
| Order book and trade rows | 564,349 |
| Volume | $340K |
| Span | 2026-12-10 05:16 to 2026-12-13 16:27 UTC |
| Size | 72.1 MB |

## Outcomes

| Market | Volume | Settled |
|---|---|---|
| Highest temperature in Hong Kong on December 12?: Will the highest temperature in Hong Kong be 21°C on December 12? | $25K | Yes |
| Highest temperature in Wellington on December 13?: Will the highest temperature in Wellington be 19°C on December 13? | $16K | No |
| Highest temperature in Hong Kong on December 12?: Will the highest temperature in Hong Kong be 20°C on December 12? | $15K | No |
| Highest temperature in Shanghai on December 13?: Will the highest temperature in Shanghai be 13°C on December 13? | $14K | No |
| Highest temperature in London on December 12?: Will the highest temperature in London be 12°C on December 12? | $13K | Yes |
| Highest temperature in Hong Kong on December 12?: Will the highest temperature in Hong Kong be 22°C on December 12? | $12K | No |
| Highest temperature in Wellington on December 13?: Will the highest temperature in Wellington be 20°C on December 13? | $12K | Yes |
| Highest temperature in London on December 12?: Will the highest temperature in London be 11°C on December 12? | $11K | No |
| Highest temperature in Hong Kong on December 12?: Will the highest temperature in Hong Kong be 23°C on December 12? | $10K | No |
| Highest temperature in Shanghai on December 13?: Will the highest temperature in Shanghai be 15°C on December 13? | $9K | Yes |
| Highest temperature in Wellington on December 13?: Will the highest temperature in Wellington be 21°C on December 13? | $9K | No |
| Highest temperature in Seoul: Will the highest temperature in Seoul (Incheon) be 8°C on December 13? | $8K | No |

All 98 markets and their outcomes are in `markets.csv` (No 90, Yes 8).

## Files

- `history-<market>-compact.parquet`: one file per market with every order book snapshot, price level change and trade (columns in the [root README](../README.md#data-format)).
- `markets.csv`: question, outcomes, winning outcome, open, close and settlement times, volume, per market.
- `snapshots.csv`: best bid, best ask, midpoint, spread and depth per stored order book, sampled every 5 minutes per market.

## Load in Python

```python
import polymarket_historical_data as phd  # pip install polymarket-historical-data

markets = phd.sample_markets("weather-12-cities-2026-12-13")
events = phd.sample_history("weather-12-cities-2026-12-13", "03fa7f69-716e-54f1-97a7-90ac5e344b83")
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
with open("weather-12-cities-2026-12-13/markets.csv") as f:
    rows = sorted(csv.DictReader(f), key=lambda r: -float(r["volume_usd"]))
    ids = [r["market_id"] for r in rows[:100]]  # the 100 largest markets
result = sdk.backtest(OpeningFader(), ids, initial_cash=10_000, data_dir="weather-12-cities-2026-12-13")
print(result.summary())
```

The full archive, through today: [marketlens.trade](https://marketlens.trade/polymarket-historical-data?utm_source=github&utm_medium=repo&utm_campaign=polymarket-historical-data).
