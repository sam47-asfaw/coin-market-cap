"""Clean and analyse a CoinMarketCap listings snapshot."""
from pathlib import Path

import numpy as np
import pandas as pd

SNAPSHOT = Path(__file__).parent / "data" / "listings-2023-12-01.csv"

# Which columns are only meaningful once a coin has been listed this many days.
CHANGE_DAYS = {"change_1h": 1, "change_24h": 1, "change_7d": 7,
               "change_30d": 30, "change_60d": 60, "change_90d": 90}


def load(path=SNAPSHOT):
    """Load a snapshot and blank out the numbers that aren't real measurements."""
    path = Path(path)
    coins = pd.read_csv(path, parse_dates=["date_added"], keep_default_na=False,
                        na_values={"market_cap": [""], "volume_24h": [""]})
    taken = pd.Timestamp(path.stem.removeprefix("listings-"))
    coins["age_days"] = (taken - coins["date_added"]).dt.days
    coins["tags"] = coins["tags"].str.split("|")

    # CoinMarketCap reports 0 when it could not verify a coin's supply. That
    # means "unknown", not "worthless".
    coins["market_cap"] = coins["market_cap"].replace(0, np.nan)
    # A coin listed last week has no 90-day change, but the API reports 0.
    for column, days in CHANGE_DAYS.items():
        coins.loc[coins["age_days"] < days, column] = np.nan
    return coins


def ranked(coins):
    """Coins with a verified market cap, biggest first, with cumulative share."""
    r = coins.dropna(subset=["market_cap"]).sort_values("market_cap", ascending=False)
    r = r.reset_index(drop=True)
    return r.assign(share=r["market_cap"] / r["market_cap"].sum(),
                    cumulative=r["market_cap"].cumsum() / r["market_cap"].sum())


def liquid(coins, min_volume=100_000):
    """Coins that really trade. Without this, one odd trade can move a price 1,000,000%."""
    return coins[coins["volume_24h"] >= min_volume]


def by_tag(coins, column="change_90d", min_coins=30):
    """Median of a column for each tag, for tags carried by at least min_coins coins."""
    tagged = coins.explode("tags").dropna(subset=[column])
    tagged = tagged[tagged["tags"] != ""]
    out = tagged.groupby("tags")[column].agg(["size", "median"])
    return out[out["size"] >= min_coins].sort_values("median", ascending=False)


def features(coins):
    """Inputs and target for the market cap model, all on a log10 scale."""
    c = coins.dropna(subset=["market_cap"])
    c = c[(c["volume_24h"] > 0) & (c["market_pairs"] > 0)]
    x = pd.DataFrame({"log_volume": np.log10(c["volume_24h"]),
                      "log_pairs": np.log10(c["market_pairs"]),
                      "log_age": np.log10(c["age_days"].clip(lower=1))})
    return x, np.log10(c["market_cap"])


def cross_validate(x, y, folds=5, seed=0):
    """Predict each coin with a linear model that never saw it. Returns the predictions."""
    a = np.column_stack([np.ones(len(x)), x.to_numpy()])
    target = y.to_numpy()
    fold = np.random.default_rng(seed).permutation(len(y)) % folds
    predicted = np.empty(len(y))
    for k in range(folds):
        train = fold != k
        weights, *_ = np.linalg.lstsq(a[train], target[train], rcond=None)
        predicted[~train] = a[~train] @ weights
    return pd.Series(predicted, index=y.index)


def r_squared(actual, predicted):
    return 1 - ((actual - predicted) ** 2).sum() / ((actual - actual.mean()) ** 2).sum()
