"""Write demo/data.js, the coins behind demo/index.html.

Usage: python build_demo.py [path to a snapshot from fetch.py]
"""
import json
import sys
from pathlib import Path

import analysis

PERIODS = ["change_24h", "change_7d", "change_30d", "change_90d"]


def main(path=analysis.SNAPSHOT):
    coins = analysis.ranked(analysis.load(path))
    rows = []
    for c in coins.to_dict("records"):
        changes = [None if c[p] != c[p] else round(c[p], 2) for p in PERIODS]
        tags = [t for t in c["tags"] if t and "portfolio" not in t]
        rows.append([c["name"], c["symbol"], float(f"{c['price']:.6g}"), round(c["market_cap"]),
                     round(c["volume_24h"]), changes, tags])
    data = {"date": Path(path).stem.removeprefix("listings-"), "coins": rows}
    out = Path(__file__).parent / "demo" / "data.js"
    out.write_text("const DATA = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n",
                   encoding="utf-8")
    print(f"Wrote {len(rows):,} coins to {out}")


if __name__ == "__main__":
    main(*sys.argv[1:])
