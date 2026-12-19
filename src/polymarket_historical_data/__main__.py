"""polymarket-historical-data command line.

    polymarket-historical-data samples
    polymarket-historical-data markets btc-up-or-down-5m --after 2026-12-01 --before 2026-12-02
    polymarket-historical-data download btc-up-or-down-5m --after 2026-12-01 --before 2026-12-02 --out data
"""

from __future__ import annotations

import argparse
import sys

import polymarket_historical_data as phd


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="polymarket-historical-data", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", action="version", version=phd.__version__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("samples", help="list the free sample datasets (no key)")
    m = sub.add_parser("markets", help="list a series' markets as CSV (free key)")
    m.add_argument("series")
    m.add_argument("--after")
    m.add_argument("--before")
    d = sub.add_parser("download", help="download Parquet for a series window or market ids (free key)")
    d.add_argument("target", nargs="+", help="a series slug, or one or more market ids")
    d.add_argument("--after")
    d.add_argument("--before")
    d.add_argument("--out", default="polymarket-data")
    d.add_argument("--full", action="store_true", help="every level change, not the compact variant")
    args = ap.parse_args(argv)

    try:
        if args.cmd == "samples":
            print(phd.samples()[["name", "title", "date", "markets", "rows"]].to_string(index=False))
        elif args.cmd == "markets":
            phd.markets(args.series, after=args.after, before=args.before).to_csv(sys.stdout, index=False)
        else:
            target = args.target[0] if len(args.target) == 1 else args.target
            out = phd.download(target, after=args.after, before=args.before, out=args.out, full=args.full)
            print(out)
    except Exception as e:  # one clear line, not a traceback
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
