"""Download today's listings from CoinMarketCap into data/listings-YYYY-MM-DD.csv.

Needs a free API key (https://coinmarketcap.com/api/) in a .env file:
    API_KEY=your-key
"""
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv

URL = "https://pro-api.coinmarketcap.com/v1/cryptocurrency/listings/latest"
CHANGES = ["1h", "24h", "7d", "30d", "60d", "90d"]


def to_rows(listings):
    """Flatten the API's nested coins into the snapshot's columns."""
    rows = []
    for c in listings:
        usd = c["quote"]["USD"]
        rows.append({"id": c["id"], "name": c["name"], "symbol": c["symbol"],
                     "rank": c["cmc_rank"], "date_added": c["date_added"][:10],
                     "tags": "|".join(c["tags"]), "market_pairs": c["num_market_pairs"],
                     "price": usd["price"], "volume_24h": usd["volume_24h"],
                     "market_cap": usd["market_cap"],
                     **{f"change_{p}": usd[f"percent_change_{p}"] for p in CHANGES}})
    return pd.DataFrame(rows)


def main():
    load_dotenv()
    key = os.getenv("API_KEY")
    if not key:
        sys.exit("Set API_KEY in a .env file first. See README.md.")
    response = requests.get(URL, params={"start": 1, "limit": 5000, "convert": "USD"},
                            headers={"X-CMC_PRO_API_KEY": key}, timeout=60)
    if not response.ok:
        sys.exit(f"CoinMarketCap answered {response.status_code}: {response.text[:300]}")
    today = datetime.now(timezone.utc).date()
    path = Path(__file__).parent / "data" / f"listings-{today}.csv"
    path.parent.mkdir(exist_ok=True)
    to_rows(response.json()["data"]).to_csv(path, index=False)
    print(f"Saved {path}")


if __name__ == "__main__":
    main()
