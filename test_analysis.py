import numpy as np
import pandas as pd
import pytest

import analysis
import fetch


def api_coin(name, cap, change, added="2020-01-01", tags=("defi",), volume=1e6):
    changes = {f"percent_change_{p}": change for p in fetch.CHANGES}
    return {"id": 1, "name": name, "symbol": name[:3], "cmc_rank": 1, "tags": list(tags),
            "date_added": added + "T00:00:00.000Z", "num_market_pairs": 5,
            "quote": {"USD": {"price": 1.0, "volume_24h": volume, "market_cap": cap, **changes}}}


@pytest.fixture
def coins(tmp_path):
    listings = [api_coin("Big", 900, 10), api_coin("nan", 100, 30),
                api_coin("Unverified", 0, 50, tags=()),
                api_coin("New", 0, 0, added="2023-11-20", volume=10)]
    path = tmp_path / "listings-2023-12-01.csv"
    fetch.to_rows(listings).to_csv(path, index=False)
    return analysis.load(path).set_index("name", drop=False)


def test_zero_market_cap_means_unknown(coins):
    assert coins["market_cap"].isna().tolist() == [False, False, True, True]


def test_new_coin_has_no_90_day_change_but_keeps_its_7_day_change(coins):
    assert pd.isna(coins.loc["New", "change_90d"])
    assert coins.loc["New", "change_7d"] == 0


def test_a_coin_called_nan_keeps_its_name(coins):
    assert coins.loc["nan", "market_cap"] == 100


def test_ranked_shares(coins):
    assert analysis.ranked(coins)["cumulative"].tolist() == pytest.approx([0.9, 1.0])


def test_by_tag_ignores_coins_without_tags(coins):
    assert analysis.by_tag(coins, min_coins=1)["median"].to_dict() == {"defi": 20}


def test_cross_validation_recovers_a_linear_rule():
    x = pd.DataFrame({"a": np.arange(50.0)})
    y = 3 * x["a"] + 2
    assert analysis.r_squared(y, analysis.cross_validate(x, y)) == pytest.approx(1)
