# 🛒 Flipkart Reviews Sentiment Analysis using Python

End-to-end, two-tier (backend + frontend) sentiment analysis project on
real Flipkart customer reviews (80,881 raw → 52,906 cleaned; avg ★ 4.012).

Live Demo: https://flipkart-sentiment-analysis-os0i.onrender.com/

## Architecture

```
┌──────────────────────────┐    REST    ┌──────────────────────────┐
│  frontend/index.html     │ ──────────▶│  backend/app.py (Flask)  │
│  HTML + CSS + Chart.js   │ ◀──────────│  /api/health             │
│  frontend/app.js         │  JSON/PNG  │  /api/kpis               │
│                          │            │  /api/rating-distribution│
└──────────────────────────┘            │  /api/sentiment-distribut│
                                        │  /api/reviews            │
                                        │  /api/top-words/<sent>   │
                                        │  /api/samples            │
                                        │  POST /api/predict       │
                                        │  /charts/<png>           │
                                        └──────────────────────────┘
```

## Folder layout

```
flipkart_sentiment_fullstack/
├── backend/
│   ├── __init__.py
│   ├── app.py            # Flask REST server (port 5000)
│   └── sentiment.py      # Rule-based polarity scorer
├── frontend/
│   ├── index.html        # Dashboard page
│   ├── styles.css        # Dark UI
│   └── app.js            # Chart.js + API calls
├── data/
│   └── flipkart_reviews.csv      # (your raw CSV, included)
├── output/
│   ├── analysis_report.json      # KPIs for the API
│   ├── clean_reviews.csv         # clean dataset
│   └── charts/
│       ├── 01_rating_distribution.png
│       ├── 02_sentiment_pie.png
│       ├── 03_length_and_wordcloud.png
│       └── 04_top_keywords_pos_vs_neg.png
├── data_analysis.py      # Stage 1 — clean + KPIs
├── visualize.py          # Stage 2 — build the PNGs
├── requirements.txt
├── .gitignore
└── README.md
```

## How to run in VS Code

```bash
# 1. Open the folder in VS Code, then in the integrated terminal:
python -m venv .venv
# activate (PowerShell)
.venv\Scripts\Activate.ps1
# or macOS/Linux
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the data pipeline (one-time)
python data_analysis.py        # → output/clean_reviews.csv + analysis_report.json
python visualize.py            # → output/charts/*.png

# 4. Start the backend (Terminal #1)
python backend/app.py
# -> 🛒 Flipkart Sentiment API running on http://127.0.0.1:5000

# 5. Open the frontend
#    Option A — recommended: install the "Live Server" VS Code extension,
#               right-click frontend/index.html → "Open with Live Server"
#    Option B — just double-click frontend/index.html
```

The dark dashboard at the top shows the **API** URL it uses; you can edit
that field if you change port (default `http://127.0.0.1:5000`).

## REST endpoints

| Method | Path | Purpose |
|---|---|---|
| GET  | /api/health                           | Liveness |
| GET  | /api/kpis                             | Total / avg / sentiment % |
| GET  | /api/rating-distribution              | Bar chart data |
| GET  | /api/sentiment-distribution           | Donut chart data |
| GET  | /api/top-words/positive\|negative\|neutral | Top-15 keyword lists |
| GET  | /api/reviews?rating=&sentiment=&keyword=&limit= | Filtered review rows |
| GET  | /api/samples                          | Voice-of-customer examples |
| POST | /api/predict   body: `{"text":"…"}`   | Live polarity prediction |
| GET  | /charts/&lt;filename&gt;              | Pre-built PNG charts |

## Key insights from your data

- **74.32 %** of reviews are 4★ / 5★ and the average rating is **4.012 ★**.
- Negative reviews are dominated by **delivery, defects, returns, refunds**.
- Positive reviews praise **camera, battery, performance, quality**.
- Lower-rated reviews are typically longer than 5★ ones (more to complain about).
