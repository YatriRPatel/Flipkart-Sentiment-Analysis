"""
Flipkart Reviews Sentiment Analysis using Python
Visualisation
===================================================
Reads output/clean_reviews.csv and produces 4 PNG charts in
output/charts/. These are served by the Flask backend at
http://127.0.0.1:5000/charts/...

Run after data_analysis.py.
"""

from pathlib import Path
import re

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from wordcloud import WordCloud

BASE_DIR  = Path(__file__).resolve().parent
CLEAN_CSV = BASE_DIR / "output" / "clean_reviews.csv"
OUT_DIR   = BASE_DIR / "output" / "charts"
OUT_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid", context="talk")
PALETTE = sns.color_palette("viridis", n_colors=5)
TITLE   = "Flipkart Reviews Sentiment Analysis using Python"

df = pd.read_csv(CLEAN_CSV)
print(f"Loaded {len(df):,} cleaned reviews.")

# ----- Chart 1 — Rating distribution ---------------------------------
fig, ax = plt.subplots(figsize=(10, 6))
order  = [1, 2, 3, 4, 5]
counts = df["rating"].value_counts().reindex(order, fill_value=0)
bars   = ax.bar(order, counts, color=PALETTE, edgecolor="black")

for b, v in zip(bars, counts):
    ax.text(b.get_x() + b.get_width() / 2, v + 500,
            f"{v:,}", ha="center", va="bottom",
            fontsize=11, fontweight="bold")

ax.axvline(df["rating"].mean(), color="crimson", linestyle="--",
           linewidth=2, label=f"Mean rating = {df['rating'].mean():.2f}")
ax.set_title(f"Distribution of Customer Ratings (1-5 stars)\n{TITLE}",
             fontsize=15)
ax.set_xlabel("Star Rating")
ax.set_ylabel("Number of Reviews")
ax.set_xticks(order); ax.legend()
plt.tight_layout()
plt.savefig(OUT_DIR / "01_rating_distribution.png", dpi=150)
plt.close()
print("✅ chart 1 -> 01_rating_distribution.png")

# ----- Chart 2 — Sentiment donut -------------------------------------
fig, ax = plt.subplots(figsize=(8, 8))
sent_order  = ["Positive", "Neutral", "Negative"]
sent_colors = ["#2ecc71", "#f1c40f", "#e74c3c"]
sent_vals   = (df["sentiment_label"]
                 .value_counts()
                 .reindex(sent_order, fill_value=0))

ax.pie(
    sent_vals,
    labels=[f"{l}\n{v:,} ({v / len(df) * 100:.1f}%)" for l, v in sent_vals.items()],
    colors=sent_colors, startangle=90,
    wedgeprops=dict(width=0.45, edgecolor="white", linewidth=2),
    textprops=dict(fontsize=13, fontweight="bold"),
)
ax.set_title(f"Overall Sentiment of Reviews\n{TITLE}",
             fontsize=16, pad=20)
plt.tight_layout()
plt.savefig(OUT_DIR / "02_sentiment_pie.png", dpi=150)
plt.close()
print("✅ chart 2 -> 02_sentiment_pie.png")

# ----- Chart 3 — Review length + Word cloud --------------------------
fig, axes = plt.subplots(1, 2, figsize=(18, 7),
                         gridspec_kw={"width_ratios": [1, 1.2]})

sns.boxplot(data=df, x="rating", y="review_length_words",
            hue="rating", ax=axes[0], palette="coolwarm",
            legend=False, showfliers=False)
axes[0].set_title("Review Length (words) by Star Rating")
axes[0].set_xlabel("Star Rating")
axes[0].set_ylabel("Number of words per review")

STOP = {"this", "that", "with", "have", "from", "they", "them", "were",
        "your", "what", "when", "will", "would", "there", "about",
        "after", "also", "just", "like", "very", "good", "nice",
        "really", "flipkart", "product", "phone"}
all_text = " ".join(
    df["clean_text"]
    .fillna("")
    .astype(str)
    .tolist()
)
all_text = re.sub(r"\b(" + "|".join(STOP) + r")\b", " ", all_text)
wc = WordCloud(width=900, height=600, background_color="white",
               max_words=150, colormap="viridis",
               collocations=False).generate(all_text)
axes[1].imshow(wc, interpolation="bilinear"); axes[1].axis("off")
axes[1].set_title("Most Frequent Words in Reviews", fontsize=15)

plt.suptitle(f"Review Length & Word Cloud - All Ratings Combined  |  {TITLE}",
             fontsize=16, y=1.02)
plt.tight_layout()
plt.savefig(OUT_DIR / "03_length_and_wordcloud.png", dpi=150)
plt.close()
print("✅ chart 3 -> 03_length_and_wordcloud.png")

# ----- Chart 4 — Top positive vs negative keywords -------------------
def top_k(text, k=12):
    tokens = [w for w in re.findall(r"\b[a-z]{4,}\b", text.lower())]
    return pd.Series(tokens).value_counts().head(k)

pos_text = " ".join(df.loc[df["rating"] >= 4, "clean_text"].astype(str))
neg_text = " ".join(df.loc[df["rating"] <= 2, "clean_text"].astype(str))

fig, axes = plt.subplots(1, 2, figsize=(18, 7))
top_k(pos_text).sort_values().plot.barh(ax=axes[0], color="#2ecc71")
axes[0].set_title("Top Words - Positive Reviews (4 & 5 stars)")
axes[0].set_xlabel("Frequency")
top_k(neg_text).sort_values().plot.barh(ax=axes[1], color="#e74c3c")
axes[1].set_title("Top Words - Negative Reviews (1 & 2 stars)")
axes[1].set_xlabel("Frequency")

plt.suptitle(f"Voice of Customer - Top Keywords  |  {TITLE}",
             fontsize=16, y=1.02)
plt.tight_layout()
plt.savefig(OUT_DIR / "04_top_keywords_pos_vs_neg.png", dpi=150)
plt.close()
print("✅ bonus  -> 04_top_keywords_pos_vs_neg.png")

print("\n🎉 All charts written to:", OUT_DIR)
