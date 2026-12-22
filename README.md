# Crypto market analysis

What did the crypto market look like on 1 December 2023? This project explores a CoinMarketCap snapshot of 5,000 coins.

**What it finds**

- Bitcoin holds about half of the market, and the top ten coins hold 82%.
- Three in four actively traded coins rose over 90 days, but the median gain (33%) trailed Bitcoin's (50%).
- There is no clear sign that the 100 biggest coins did better or worse than smaller ones.
- Trading volume, number of markets and age explain about 61% of the variation in market cap.

## Try the demo

Open `demo/index.html` in a browser. Switch the period, filter by category, and search or sort every coin.

## Run the analysis

```
pip install -r requirements.txt
jupyter notebook notebook.ipynb
```

The snapshot is included, so this needs no API key.

## Use today's market

1. Get a free key from [CoinMarketCap](https://coinmarketcap.com/api/).
2. Put `API_KEY=your-key` in a file called `.env`. Git ignores that file.
3. Run `python fetch.py`, which saves `data/listings-YYYY-MM-DD.csv`.
4. Pass that file to `analysis.load()` in the notebook, or to `python build_demo.py`.

The written conclusions in the notebook and the demo describe the 2023 snapshot, so update them if you change the data.

| File | What it is |
|---|---|
| `notebook.ipynb` | The analysis, with explanations and charts |
| `analysis.py` | Cleaning, ranking, tag and model functions |
| `fetch.py` | Downloads a new snapshot |
| `build_demo.py` | Rebuilds `demo/data.js` from a snapshot |
| `test_analysis.py` | Tests, run with `pytest` |

None of this is investment advice.
