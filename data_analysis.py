"""
Flipkart Reviews Sentiment Analysis using Python
Data Cleaning & Analysis
==================================================
Loads data/flipkart_reviews.csv, cleans it, computes summary metrics
& insights, and writes:
  - output/clean_reviews.csv    (cleaned dataset)
  - output/analysis_report.json (KPIs consumed by the Flask API)

Run once before launching backend/app.py.
"""

import json
import re
from pathlib import Path

import pandas as pd

# ------------------------------------------------------------------
# Paths
# ------------------------------------------------------------------
BASE_DIR   = Path(__file__).resolve().parent
DATA_DIR   = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

RAW_CSV     = DATA_DIR / "flipkart_reviews.csv"
CLEAN_CSV   = OUTPUT_DIR / "clean_reviews.csv"
REPORT_JSON = OUTPUT_DIR / "analysis_report.json"

if not RAW_CSV.exists():
    raise FileNotFoundError(
        f"{RAW_CSV} not found. Place your CSV inside data/ and rename "
        "to flipkart_reviews.csv."
    )

# ------------------------------------------------------------------
# 1. Load
# ------------------------------------------------------------------
print(f"📥 Loading {RAW_CSV.name} ...")
df = pd.read_csv(RAW_CSV)
print(f"   raw shape : {df.shape}")
print(f"   columns   : {list(df.columns)}")

# ------------------------------------------------------------------
# 2. Clean
# ------------------------------------------------------------------
print("🧹 Cleaning ...")
df.columns = (df.columns.str.strip()
                        .str.lower()
                        .str.replace(" ", "_", regex=False))

before = len(df)
df = df.drop_duplicates().reset_index(drop=True)
print(f"   removed {before - len(df)} duplicate rows")

before = len(df)
df = df.dropna(subset=["review_text"]).reset_index(drop=True)
print(f"   removed {before - len(df)} null-text rows")


def clean_text(t: str) -> str:
    if not isinstance(t, str):
        return ""
    t = t.lower()
    t = re.sub(r"http\S+", " ", t)
    t = re.sub(r"[^a-z0-9\s\.\,\!\?]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


df["clean_text"] = df["review_text"].astype(str).apply(clean_text)
df["review_length_chars"] = df["clean_text"].str.len()
df["review_length_words"] = df["clean_text"].str.split().str.len()
df["sentiment_label"] = df["rating"].map(
    {1: "Negative", 2: "Negative", 3: "Neutral",
     4: "Positive", 5: "Positive"})
df["is_positive"] = (df["rating"] >= 4).astype(int)
df["is_negative"] = (df["rating"] <= 2).astype(int)
print(f"   cleaned shape: {df.shape}")

# ------------------------------------------------------------------
# 3. Save cleaned file
# ------------------------------------------------------------------
df.to_csv(CLEAN_CSV, index=False)
print(f"💾 Cleaned data -> {CLEAN_CSV}")

# ------------------------------------------------------------------
# 4. KPIs & insights
# ------------------------------------------------------------------
report = {
    "total_reviews":        int(len(df)),
    "avg_rating":           round(float(df["rating"].mean()), 3),
    "median_rating":        float(df["rating"].median()),
    "positive_pct":         round(df["is_positive"].mean() * 100, 2),
    "negative_pct":         round(df["is_negative"].mean() * 100, 2),
    "neutral_pct":          round(float((df["rating"] == 3).mean() * 100), 2),
    "avg_review_words":     round(float(df["review_length_words"].mean()), 1),
    "longest_review_chars": int(df["review_length_chars"].max()),
    "rating_distribution":    df["rating"].value_counts().sort_index().astype(int).to_dict(),
    "sentiment_distribution": df["sentiment_label"].value_counts().astype(int).to_dict(),
}

STOP = {"this", "that", "with", "have", "from", "they", "them", "were",
        "your", "what", "when", "will", "would", "there", "about",
        "after", "also", "just", "like", "very", "good", "nice",
        "flipkart", "product", "phone", "really"}


def top_words(subset, n=15):
    text = " ".join(subset["clean_text"].tolist())
    tokens = [w for w in re.findall(r"\b[a-z]{4,}\b", text) if w not in STOP]
    freq = pd.Series(tokens).value_counts().head(n)
    return [{"word": w, "count": int(c)} for w, c in freq.items()]


report["top_words_positive"] = top_words(df[df["sentiment_label"] == "Positive"])
report["top_words_negative"] = top_words(df[df["sentiment_label"] == "Negative"])
report["top_words_neutral"]  = top_words(df[df["sentiment_label"] == "Neutral"])


def sample_reviews(subset, n=3):
    return subset["review_text"].astype(str).sample(
        min(n, len(subset)), random_state=42).tolist()


report["sample_positive"] = sample_reviews(df[df["rating"] == 5])
report["sample_negative"] = sample_reviews(df[df["rating"] == 1])

with open(REPORT_JSON, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2, ensure_ascii=False)
print(f"📊 Analysis report -> {REPORT_JSON}")

print("\n=== KEY METRICS ===")
for k, v in report.items():
    if isinstance(v, (int, float, str)):
        print(f"  {k:30s} {v}")
print("====================\n✅ Done.")
