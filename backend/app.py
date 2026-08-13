"""
backend/app.py
--------------
Flask REST API that serves the "Flipkart Reviews Sentiment Analysis
using Python" project. Run with:

    python backend/app.py

Then open frontend/index.html (via VS Code Live Server, or directly)
and it will talk to this API on http://127.0.0.1:5000.
"""

import json
import re
import sys
from collections import Counter
from pathlib import Path

import pandas as pd
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

# Make this file runnable both as `python backend/app.py` (direct run)
# and `python -m backend.app`. The fallback covers the direct-run case.
try:
    from backend.sentiment import predict
except ImportError:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from sentiment import predict

BASE_DIR  = Path(__file__).resolve().parents[1]
CLEAN_CSV = BASE_DIR / "output" / "clean_reviews.csv"
REPORT    = BASE_DIR / "output" / "analysis_report.json"
CHART_DIR = BASE_DIR / "output" / "charts"

app = Flask(__name__)
CORS(app)  # allow the frontend (any origin) to call us

# One-time load (cached forever)
_DF: pd.DataFrame | None = None
_REPORT: dict = {}


def _load() -> tuple[pd.DataFrame | None, dict]:
    global _DF, _REPORT
    if _DF is None and CLEAN_CSV.exists():
        _DF = pd.read_csv(CLEAN_CSV)
    if not _REPORT and REPORT.exists():
        with open(REPORT, "r", encoding="utf-8") as f:
            _REPORT = json.load(f)
    return _DF, _REPORT


@app.get("/api/health")
def health():
    return jsonify({
        "status": "ok",
        "service": "flipkart-sentiment-api",
        "title": "Flipkart Reviews Sentiment Analysis using Python",
    })


@app.get("/api/kpis")
def kpis():
    _, r = _load()
    if r:
        return jsonify({k: r[k] for k in [
            "total_reviews", "avg_rating",
            "positive_pct", "negative_pct",
            "neutral_pct", "avg_review_words",
        ]})
    df, _ = _load()
    if df is None:
        return jsonify({"error": "clean_reviews.csv not found."
                                  " Run: python data_analysis.py"}), 404
    return jsonify({
        "total_reviews":    int(len(df)),
        "avg_rating":       round(float(df["rating"].mean()), 3),
        "positive_pct":     round((df["is_positive"].mean() * 100), 2),
        "negative_pct":     round((df["is_negative"].mean() * 100), 2),
        "neutral_pct":      round(float((df["rating"] == 3).mean() * 100), 2),
        "avg_review_words": round(float(df["review_length_words"].mean()), 1),
    })


@app.get("/api/rating-distribution")
def rating_dist():
    df, _ = _load()
    if df is None:
        return jsonify({"error": "clean_reviews.csv not found"}), 404
    counts = (df["rating"].value_counts()
                .reindex([1, 2, 3, 4, 5], fill_value=0)
                .astype(int).to_dict())
    return jsonify(counts)


@app.get("/api/sentiment-distribution")
def sentiment_dist():
    df, _ = _load()
    if df is None:
        return jsonify({"error": "clean_reviews.csv not found"}), 404
    counts = (df["sentiment_label"]
                .value_counts()
                .reindex(["Positive", "Neutral", "Negative"], fill_value=0)
                .astype(int).to_dict())
    return jsonify(counts)


@app.get("/api/top-words/<sentiment>")
def top_words(sentiment: str):
    df, r = _load()
    if df is None and not r:
        return jsonify({"error": "data not loaded"}), 404
    if r and f"top_words_{sentiment}" in r:
        return jsonify(r[f"top_words_{sentiment}"])
    pos_map = {"pos": "Positive", "neg": "Negative", "neu": "Neutral"}
    label = pos_map.get(sentiment, sentiment.capitalize())
    sub = df[df["sentiment_label"] == label]["clean_text"].tolist()
    text = " ".join(sub)
    tokens = [w for w in re.findall(r"\b[a-z]{4,}\b", text)
              if w not in {"very", "good", "phone", "flipkart",
                           "product", "really", "nice"}]
    return jsonify([{"word": w, "count": int(c)}
                    for w, c in Counter(tokens).most_common(15)])


@app.get("/api/reviews")
def reviews():
    df, _ = _load()
    if df is None:
        return jsonify({"error": "clean_reviews.csv not found"}), 404

    rating_arg  = request.args.get("rating", "1,2,3,4,5")
    sentiment_a = request.args.get("sentiment", "Positive,Neutral,Negative")
    keyword     = request.args.get("keyword", "").strip().lower()
    limit       = int(request.args.get("limit", 200))

    ratings = [int(x) for x in rating_arg.split(",") if x.strip().isdigit()]
    sents   = [s.strip() for s in sentiment_a.split(",") if s.strip()]

    out = df[df["rating"].isin(ratings) &
             df["sentiment_label"].isin(sents)]
    if keyword:
        out = out[out["clean_text"].str.contains(keyword, na=False)]

    out = out[["rating", "sentiment_label",
               "review_text", "review_length_words"]].head(limit)

    return jsonify({
        "count": len(out),
        "rows":  out.fillna("").to_dict(orient="records"),
    })


@app.get("/api/samples")
def samples():
    df, r = _load()
    if r:
        return jsonify({
            "sample_positive": r.get("sample_positive", []),
            "sample_negative": r.get("sample_negative", []),
        })
    if df is None:
        return jsonify({"error": "clean_reviews.csv not found"}), 404
    n = min(3, (df["rating"] == 5).sum())
    m = min(3, (df["rating"] == 1).sum())
    return jsonify({
        "sample_positive": df[df["rating"] == 5]
                            ["review_text"].astype(str)
                            .sample(n, random_state=42).tolist(),
        "sample_negative": df[df["rating"] == 1]
                            ["review_text"].astype(str)
                            .sample(m, random_state=42).tolist(),
    })


@app.post("/api/predict")
def live_predict():
    data = request.get_json(force=True, silent=True) or {}
    return jsonify(predict(data.get("text", "")))


@app.get("/charts/<path:filename>")
def charts(filename: str):
    return send_from_directory(CHART_DIR, filename)


if __name__ == "__main__":
    print("🛒 Flipkart Sentiment API running on http://127.0.0.1:5000")
    print("🛒 Project: Flipkart Reviews Sentiment Analysis using Python")
    app.run(host="127.0.0.1", port=5000, debug=False)
