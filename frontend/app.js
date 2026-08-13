/* =========================================================
   frontend/app.js
   Project: Flipkart Reviews Sentiment Analysis using Python
   Talks to the Flask backend at http://127.0.0.1:5000
   ========================================================= */

// ---------- DOM helpers ----------
const $ = (id) => document.getElementById(id);
const apiInput = $("apiBase");

// Build the base URL once and trim a trailing "/api" if the user typed it
function baseUrl() {
  let v = apiInput.value.trim().replace(/\/+$/, "");
  if (!v.endsWith("/api")) v += "/api";
  return v;
}

// ---------- Status dot ----------
async function ping() {
  const dot = $("apiStatus");
  dot.className = "dot dot-grey";
  try {
    const r = await fetch(baseUrl() + "/health", { cache: "no-store" });
    dot.className = r.ok ? "dot dot-green" : "dot dot-red";
  } catch {
    dot.className = "dot dot-red";
  }
}
$("apiStatus").addEventListener("click", ping);
apiInput.addEventListener("change", () => { localStorage.setItem("api", apiInput.value); ping(); });
if (localStorage.getItem("api")) apiInput.value = localStorage.getItem("api");

// ---------- Charts ----------
let chartRatings, chartSentiment, chartKeywords;

async function fetchJSON(path) {
  const r = await fetch(baseUrl() + path, { cache: "no-store" });
  if (!r.ok) throw new Error(`HTTP ${r.status} on ${path}`);
  return r.json();
}

// Chart 1 — Rating distribution
async function renderRatings() {
  const data = await fetchJSON("/rating-distribution");
  const labels = Object.keys(data).map(k => `${k}★`);
  const values = Object.values(data);

  const ctx = $("chartRatings").getContext("2d");
  if (chartRatings) chartRatings.destroy();
  chartRatings = new Chart(ctx, {
    type: "bar",
    data: {
      labels,
      datasets: [{
        label: "#Reviews",
        data: values,
        backgroundColor: ["#e74c3c","#f39c12","#f1c40f","#3498db","#2ecc71"],
        borderRadius: 6,
      }],
    },
    options: {
      responsive: true, plugins: { legend: { display: false } },
      scales: { y: { beginAtZero: true, ticks: { color: "#dde" },
                     grid:  { color: "#2c3170" } },
                x: { ticks: { color: "#dde" }, grid: { display: false } } },
    },
  });
}

// Chart 2 — Sentiment share
async function renderSentiment() {
  const data = await fetchJSON("/sentiment-distribution");
  const labels = Object.keys(data);
  const values = Object.values(data);
  const colors = ["#2ecc71", "#f1c40f", "#e74c3c"];

  const ctx = $("chartSentiment").getContext("2d");
  if (chartSentiment) chartSentiment.destroy();
  chartSentiment = new Chart(ctx, {
    type: "doughnut",
    data: { labels, datasets: [{ data: values, backgroundColor: colors,
                                 borderColor: "#0f1226", borderWidth: 3 }] },
    options: { responsive: true,
               plugins: { legend: { labels: { color: "#dde" } } },
               cutout: "55%" },
  });
}

// Chart 3 — Top keywords (Positive vs Negative)
async function renderKeywords() {
  const [pos, neg] = await Promise.all([
    fetchJSON("/top-words/positive"),
    fetchJSON("/top-words/negative"),
  ]);
  const labels = pos.map(x => x.word);
  const posVals = pos.map(x => x.count);
  const negVals = neg.map(x => x.count);

  const ctx = $("chartKeywords").getContext("2d");
  if (chartKeywords) chartKeywords.destroy();
  chartKeywords = new Chart(ctx, {
    type: "bar",
    data: {
      labels,
      datasets: [
        { label: "Positive", data: posVals, backgroundColor: "#2ecc71", borderRadius: 4 },
        { label: "Negative", data: negVals, backgroundColor: "#e74c3c", borderRadius: 4 },
      ],
    },
    options: {
      responsive: true,
      indexAxis: "y",
      plugins: { legend: { labels: { color: "#dde" } } },
      scales: { x: { beginAtZero: true, ticks: { color: "#dde" },
                     grid: { color: "#2c3170" } },
                y: { ticks: { color: "#dde" }, grid: { display: false } } },
    },
  });
}

// ---------- KPIs ----------
async function renderKpis() {
  const k = await fetchJSON("/kpis");
  $("kpi-total").textContent = (k.total_reviews ?? 0).toLocaleString();
  $("kpi-avg").textContent   = k.avg_rating ? `${k.avg_rating} ★` : "—";
  $("kpi-pos").textContent   = (k.positive_pct ?? 0) + "%";
  $("kpi-neu").textContent   = (k.neutral_pct  ?? 0) + "%";
  $("kpi-neg").textContent   = (k.negative_pct ?? 0) + "%";
}

// ---------- Voice-of-Customer samples ----------
async function renderSamples() {
  const s = await fetchJSON("/samples");
  const ulP = $("vocPos"), ulN = $("vocNeg");
  ulP.innerHTML = ""; ulN.innerHTML = "";
  (s.sample_positive || []).forEach(t => {
    const li = document.createElement("li"); li.textContent = `"${t}"`; ulP.appendChild(li);
  });
  (s.sample_negative || []).forEach(t => {
    const li = document.createElement("li"); li.textContent = `"${t}"`; ulN.appendChild(li);
  });
}

// ---------- Filtered reviews table ----------
async function renderReviews() {
  const ratings = Array.from(document.querySelectorAll(
    "#ratingChips input:checked")).map(i => i.value).join(",");
  const sents = Array.from(document.querySelectorAll(
    ".filters input[type=checkbox]:not(#ratingChips input):checked"
  )).map(i => i.value).join(",");
  const kw = $("kw").value.trim();

  const qs = new URLSearchParams({ rating: ratings, sentiment: sents,
                                   keyword: kw, limit: 200 });
  const data = await fetchJSON("/reviews?" + qs.toString());
  $("revCount").textContent = data.count.toLocaleString();

  const body = $("revBody");
  body.innerHTML = "";
  data.rows.forEach(r => {
    const cls = r.sentiment_label === "Positive" ? "pos"
              : r.sentiment_label === "Neutral"  ? "neu" : "neg";
    const tr = document.createElement("tr");
    tr.innerHTML =
      `<td><span class="rating-pill ${cls}">${r.rating}★</span></td>` +
      `<td>${r.sentiment_label}</td>` +
      `<td>${r.review_length_words}</td>` +
      `<td></td>`;
    tr.lastChild.textContent = r.review_text;
    body.appendChild(tr);
  });
}

$("btnApply").addEventListener("click", renderReviews);

// ---------- Live predictor ----------
$("btnPredict").addEventListener("click", async () => {
  const t = $("predictText").value.trim();
  if (!t) return;
  const r = await fetch(baseUrl() + "/predict", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text: t })
  }).then(r => r.json());

  const badge = $("predictResult");
  badge.textContent = r.label;
  badge.style.background = r.label === "Positive" ? "rgba(46,204,113,.3)"
                       : r.label === "Negative" ? "rgba(231,76,60,.3)"
                                                : "rgba(241,196,15,.3)";
  $("predictMeta").textContent =
    `polarity=${r.score}, posHits=${r.pos}, negHits=${r.neg}, tokens=${r.tokens}`;
});

// ---------- Pre-built chart thumbs ----------
function setThumb(id, file) {
  const img = $(id);
  img.src = baseUrl().replace(/\/api$/, "") + "/charts/" + file;
  img.onerror = () => { img.style.display = "none"; };
}

function hydrate() {
  setThumb("png1", "01_rating_distribution.png");
  setThumb("png2", "02_sentiment_pie.png");
  setThumb("png3", "03_length_and_wordcloud.png");
  setThumb("png4", "04_top_keywords_pos_vs_neg.png");
}

// ---------- Bootstrap ----------
(async function init() {
  await ping();
  try {
    await Promise.all([
      renderKpis(), renderRatings(), renderSentiment(),
      renderKeywords(), renderSamples(),
    ]);
    hydrate();
    await renderReviews();
  } catch (e) {
    console.error(e);
    alert("Couldn't reach the API.\n1) Is the backend running? (python backend/app.py)\n"
        + "2) Try changing the API URL at the top of the page.");
  }
})();
