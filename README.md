# 🎬 Netflix Insights Studio

An enterprise-grade interactive analytics dashboard built with **Streamlit** and **Python**, providing deep intelligence on the global Netflix content catalog.

![Netflix Insights Studio](image.webp)

---

## 🚀 Features

### 📊 Main Dashboard
- **Live KPI Metrics** — Total Titles, Movies, TV Shows, and Top Content Country
- **Content Type Distribution** — Interactive donut chart
- **Top Rated Content** — Bar chart of audience ratings
- **Release Trend (2000–Present)** — Area chart of yearly content output
- **Top Content-Producing Countries** — Ranked horizontal bar chart

### 🎛️ Interactive Filtering Engine
Drill down dynamically using the sidebar:
- 🗓️ **Release Year Range** — dual-handle slider
- 🎬 **Content Type** — Movie vs. TV Show
- 🔞 **Audience Rating** — (TV-MA, PG-13, R, etc.)

> All charts and metrics update in real-time based on your filter selections.

### 🎬 Cast & Director Intelligence
- **Top Directors** — Ranked by total titles produced
- **Star Power** — Most frequently appearing actors on the platform
- **Director–Actor Collaboration Synergy** — Identifies powerful creative partnerships

### 🧠 Semantic Analysis (NLP)
- **Thematic Word Cloud** — Most common themes across Netflix synopses
- **Sentiment Scatter Plot** — Each title plotted by polarity & subjectivity
- **Tone Distribution** — Counts of Positive / Neutral / Dark content
- **Sentiment Trend Over Time** — Has Netflix content gotten darker or lighter?

---

## 🛠️ Tech Stack

| Tool | Purpose |
|------|---------|
| `Streamlit` | Web dashboard framework |
| `Pandas` | Data wrangling & analysis |
| `Plotly` | Interactive visualizations |
| `Matplotlib` | Word cloud rendering |
| `WordCloud` | Thematic text visualization |
| `TextBlob` | NLP sentiment analysis |

---

## ⚙️ Setup & Installation

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/netflix-insights-studio.git
cd netflix-insights-studio

# 2. Install dependencies
pip install -r requirements.txt

# 3. Download TextBlob corpora
python -m textblob.download_corpora

# 4. Run the dashboard
streamlit run app.py
```

---

## 📁 Dataset

This project uses the [Netflix Movies and TV Shows](https://www.kaggle.com/datasets/shivamb/netflix-shows) dataset from Kaggle.

Download `netflix_titles.csv` and upload it through the **Data Ingestion** panel in the sidebar when the app launches.

---

## 📸 Screenshots

> Upload your dataset and explore 3 powerful analytical tabs.

---

## 📄 License

MIT License — feel free to fork, modify, and use.
