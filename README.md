# TechPulse - Tech News & Market Impact Dashboard

A real-time web dashboard that aggregates the latest technology news from top sources and correlates them with stock market movements, helping you stay informed about how tech headlines impact financial markets.

---

## Table of Contents

1. [Features](#features)
2. [Requirements](#requirements)
3. [Installation](#installation)
4. [Running the App](#running-the-app)
5. [Usage Guide](#usage-guide)
6. [Configuration](#configuration)
7. [API Reference](#api-reference)
8. [Troubleshooting](#troubleshooting)
9. [Architecture](#architecture)

---

## Features

- **Live Tech News Feed** — Aggregates headlines from 10 top tech publications (TechCrunch, The Verge, Ars Technica, Wired, MIT Tech Review, Hacker News, VentureBeat, ZDNet, Engadget, TechRadar)
- **Market Ticker Bar** — Scrolling real-time ticker showing 18 stock indices and tech stocks with 5-day sparkline charts
- **Sentiment Analysis** — Automatic classification of each article as Bullish, Bearish, or Neutral based on headline and summary content
- **News-Market Impact Panel** — Visual correlation showing how news sentiment aligns with actual stock price movement
- **Trending Topics** — Auto-extracted hot topics from current headlines with frequency counts
- **Smart Ticker Tagging** — Automatically links news articles to relevant stock tickers (e.g., AI article tags NVDA, MSFT, GOOGL)
- **Search & Filter** — Full-text search, sentiment filter tabs, and source dropdown filter
- **Auto-Refresh** — Background data refresh every 30 minutes
- **Responsive Design** — Works on desktop, tablet, and mobile screens
- **Offline Cache** — Serves cached data instantly; fetches don't block page loads

---

## Requirements

| Component | Version |
|-----------|---------|
| Python | 3.8 or higher |
| pip | 21.0 or higher |
| Internet | Required for RSS feeds and Yahoo Finance API |
| Browser | Any modern browser (Chrome, Firefox, Safari, Edge) |

---

## Installation

### Step 1: Download or Clone

```bash
# If you have the project folder
cd tech-news-market-app

# Or clone from your repository
git clone <your-repo-url>
cd tech-news-market-app
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `flask` — Web framework
- `feedparser` — RSS feed parser
- `requests` — HTTP client
- `yfinance` — Yahoo Finance market data
- `apscheduler` — Background job scheduler
- `beautifulsoup4` — HTML content cleaning

### Step 3: Verify Installation

```bash
python3 -c "import flask, feedparser, yfinance, apscheduler; print('All dependencies OK')"
```

---

## Running the App

### Start the Server

```bash
python3 app.py
```

On first launch, the app will:
1. Fetch news from all 10 RSS sources (~15-20 seconds)
2. Pull market data for 18 tickers from Yahoo Finance (~10-15 seconds)
3. Compute sentiment, trending topics, and impact analysis
4. Start the web server on port 5050

### Access the Dashboard

Open your browser and navigate to:

```
http://localhost:5050
```

### Stop the Server

Press `Ctrl+C` in the terminal to stop.

---

## Usage Guide

### Dashboard Layout

```
+--------------------------------------------------------------+
|  HEADER: Logo, Last Updated, Search Bar, Refresh Button      |
+--------------------------------------------------------------+
|  MARKET TICKER: Scrolling bar with stock prices & sparklines  |
+--------------------------------------------------------------+
|                              |                                |
|   NEWS FEED                  |   SIDEBAR                     |
|   - Filter tabs              |   - News-Market Impact        |
|   - Source dropdown          |   - Trending Topics           |
|   - Article cards with:      |   - Market Indices            |
|     - Source badge           |   - Tech Stocks               |
|     - Sentiment indicator    |                                |
|     - Headline (clickable)   |                                |
|     - Summary preview        |                                |
|     - Related tickers        |                                |
|                              |                                |
+--------------------------------------------------------------+
|  FOOTER: Refresh schedule info                                |
+--------------------------------------------------------------+
```

### Reading News

Each news card displays:
- **Source Badge** — Color-coded by publication (green = TechCrunch, purple = The Verge, orange = Hacker News)
- **Sentiment Indicator** — Triangle up (Bullish/green), triangle down (Bearish/red), or dash (Neutral/gray)
- **Headline** — Click to open full article in a new tab
- **Summary** — First 200 characters of the article
- **Related Tickers** — Stock symbols affected by this news (e.g., $NVDA, $MSFT)

### Filtering News

| Action | How To |
|--------|--------|
| Filter by sentiment | Click "All News", "Bullish", or "Bearish" tabs |
| Filter by source | Use the dropdown menu on the right side of filter tabs |
| Search by keyword | Type in the search bar (filters in real-time with 300ms debounce) |
| Search by topic | Click any topic in the "Trending Topics" sidebar panel |
| Clear filters | Clear the search bar and select "All News" + "All Sources" |

### Understanding the Market Ticker Bar

The scrolling bar at the top shows:
- **Stock name** and **current price**
- **% change** from previous day (green = up, red = down)
- **Sparkline** — Mini 5-day chart showing price trend

Hover over the ticker bar to pause scrolling.

### News-Market Impact Panel

This panel shows which stocks are most mentioned in the news and how the sentiment aligns with market movement:
- **Green dots** = bullish articles mentioning this stock
- **Red dots** = bearish articles mentioning this stock
- **Gray dots** = neutral articles
- **% change** = actual stock price change today

When sentiment and price movement align (e.g., mostly green dots + positive %), the correlation is strong.

### Refreshing Data

| Method | Timing |
|--------|--------|
| Automatic | Every 30 minutes (background scheduler) |
| Manual | Click "Refresh" button in header |
| First launch | Immediate fetch if no cached data |

After clicking Refresh, the page auto-reloads in ~20 seconds with fresh data.

---

## Configuration

### Changing the Refresh Interval

In `app.py`, modify line:
```python
scheduler.add_job(refresh_data, "interval", minutes=30)
```
Change `minutes=30` to your preferred interval.

### Adding/Removing News Sources

Edit the `TECH_RSS_FEEDS` list in `app.py`:
```python
TECH_RSS_FEEDS = [
    ("Source Name", "https://example.com/rss/feed.xml"),
    # Add or remove entries here
]
```

### Adding/Removing Stock Tickers

Edit the `MARKET_TICKERS` dictionary in `app.py`:
```python
MARKET_TICKERS = {
    "Display Name": "TICKER_SYMBOL",
    # Examples:
    "NVIDIA": "NVDA",
    "Reliance": "RELIANCE.NS",  # .NS suffix for NSE India
    "Bitcoin": "BTC-USD",       # Crypto supported
}
```

### Adding Keyword-to-Ticker Mappings

Edit `TECH_KEYWORDS_TO_TICKERS` to link news keywords to stocks:
```python
TECH_KEYWORDS_TO_TICKERS = {
    "keyword": ["TICKER1", "TICKER2"],
    # Example:
    "spotify": ["SPOT"],
    "gaming": ["MSFT", "SONY", "NTDOY"],
}
```

### Changing the Port

In `app.py`, modify:
```python
app.run(debug=True, port=5050, use_reloader=False)
```
Change `5050` to your desired port.

---

## API Reference

The app exposes a JSON API for programmatic access.

### GET /api/data

Returns all cached data (news, market, trending, impact).

```bash
curl http://localhost:5050/api/data
```

**Response:**
```json
{
  "news": [...],
  "market": {...},
  "trending": [...],
  "impact": [...],
  "last_updated": "2026-06-29 21:25:53"
}
```

### GET /api/news

Returns filtered news articles.

**Query Parameters:**
| Parameter | Description | Example |
|-----------|-------------|---------|
| `source` | Filter by publication name | `?source=TechCrunch` |
| `sentiment` | Filter by sentiment | `?sentiment=bullish` |
| `q` | Full-text search | `?q=nvidia` |

```bash
curl "http://localhost:5050/api/news?sentiment=bullish&q=ai"
```

### POST /api/refresh

Triggers a background data refresh.

```bash
curl -X POST http://localhost:5050/api/refresh
```

---

## Troubleshooting

### App won't start

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` |
| Port 5050 already in use | Kill existing process: `lsof -ti:5050 \| xargs kill` or change port in `app.py` |
| SSL/TLS warning about LibreSSL | Safe to ignore — does not affect functionality |

### No news showing

| Issue | Solution |
|-------|----------|
| First launch takes time | Wait 20-30 seconds for initial data fetch |
| Network/firewall blocking RSS | Check internet connection; corporate proxies may block RSS feeds |
| All feeds failing | Check terminal output for error messages per source |

### Market data missing or zero

| Issue | Solution |
|-------|----------|
| Market is closed (weekend/holiday) | Data shows last available trading day |
| Yahoo Finance rate limit | Wait a few minutes and refresh; reduce ticker count if persistent |
| Indian market tickers (.NS/.BO) showing 0 | These may have delayed data outside market hours (IST 9:15-15:30) |

### Slow performance

| Issue | Solution |
|-------|----------|
| Initial load slow | Only the first fetch is slow; subsequent page loads serve from cache |
| Too many tickers | Remove less critical tickers from `MARKET_TICKERS` |
| High memory usage | Reduce `articles[:60]` count in `fetch_news()` |

---

## Architecture

```
tech-news-market-app/
├── app.py                  # Main application (Flask server + data logic)
├── requirements.txt        # Python dependencies
├── data/
│   └── news_cache.json     # Cached data (auto-generated, gitignored)
└── templates/
    └── index.html          # Frontend (Tailwind CSS + vanilla JS)
```

### Data Flow

```
RSS Feeds (10 sources)     Yahoo Finance API
        |                         |
        v                         v
   fetch_news()             fetch_market_data()
        |                         |
        +--- analyze_sentiment ---+
        |                         |
        +-- compute_trending -----+
        |                         |
        +-- compute_impact -------+
        |                         |
        v                         v
     news_cache.json (single JSON file)
              |
              v
     Flask serves to browser
              |
              v
     Frontend renders with Tailwind + JS
```

### Key Design Decisions

- **JSON file cache** — Simple, no database needed. Data is small (~200KB).
- **Background thread refresh** — Non-blocking. Users always get instant page loads from cache.
- **RSS over APIs** — No API keys required. Works immediately out of the box.
- **Yahoo Finance** — Free, no registration, supports global markets.
- **Tailwind via CDN** — Zero build step. Single HTML file with no bundler.
- **Keyword-based sentiment** — Lightweight, runs instantly. No ML model dependency.

---

## License

MIT License. Free to use, modify, and distribute.

---

## Credits

- News sources: TechCrunch, The Verge, Ars Technica, Wired, MIT Technology Review, Hacker News, VentureBeat, ZDNet, Engadget, TechRadar
- Market data: Yahoo Finance (via yfinance library)
- UI framework: Tailwind CSS
- Built with Python + Flask
