# Crypto price direction predictor

A small end-to-end ML system that predicts whether a cryptocurrency's price
will go up or down the next day, based on recent price/volume behavior.
Built as a learning project to practice a full pipeline: data ingestion,
feature engineering, model training/evaluation, and serving predictions
through a REST API.

## What this is (and isn't)

This project predicts short-term price **direction**, not magnitude, using
a small set of engineered features (rolling returns, volatility, volume
change) and a Random Forest classifier.

**Honest limitation:** short-term crypto price movement is close to random,
and this model does not reliably beat a naive baseline (always predicting
the majority class) on held-out data. That result is reported directly in
the evaluation output rather than hidden. The value of this project is in
the pipeline and evaluation methodology, not in a trading edge — this is
explicitly not financial advice.

## Architecture

```
CoinGecko API  ->  fetch_data.py  ->  data/combined_raw.csv
                                            |
                                    build_features.py
                                            |
                                    data/features.csv
                                            |
                                     train_model.py
                                            |
                              models/price_direction_model.joblib
                                            |
                                    FastAPI (api/main.py)
                                            |
                                     REST endpoints
```

## Setup

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Running the pipeline

```bash
python scripts/fetch_data.py       # pulls 90 days of history for 6 coins
python scripts/build_features.py   # engineers features + labels
python scripts/train_model.py      # trains + evaluates the model
```

## Running the API

```bash
uvicorn api.main:app --reload
```

Then visit `http://127.0.0.1:8000/docs` for interactive API docs, or try:

- `GET /coins` — list of tracked coins
- `GET /history/bitcoin?days=14` — recent price history
- `GET /predict/bitcoin` — next-day direction prediction + confidence
- `GET /model/metrics` — saved evaluation metrics (accuracy, precision, recall, F1, baseline)

## Model details

- **Features:** 3-day avg return, 7-day avg return, 7-day volatility, volume change
- **Model:** Random Forest classifier (scikit-learn), `max_depth=5` to limit overfitting on a small dataset
- **Evaluation:** held-out test split, compared against a naive majority-class baseline
- **Target:** binary — did price close higher the next day?

## Possible extensions

- Add more coins and a longer history window
- Try gradient boosting (XGBoost/LightGBM) and compare
- Add walk-forward validation instead of a random train/test split (more appropriate for time series)
- Add a lightweight frontend to visualize predictions alongside live price
- Containerize with Docker and deploy the API

## Tech stack

Python, pandas, scikit-learn, FastAPI, CoinGecko public API
