import json
import time
import threading
from datetime import datetime, timedelta
from pathlib import Path
from collections import Counter

import feedparser
import requests
import yfinance as yf
from flask import Flask, render_template, jsonify, request
from apscheduler.schedulers.background import BackgroundScheduler
from bs4 import BeautifulSoup

app = Flask(__name__)

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)
DATA_FILE = DATA_DIR / "news_cache.json"
HISTORY_FILE = DATA_DIR / "market_history.json"

TECH_RSS_FEEDS = [
    ("TechCrunch", "https://techcrunch.com/feed/"),
    ("The Verge", "https://www.theverge.com/rss/index.xml"),
    ("Ars Technica", "https://feeds.arstechnica.com/arstechnica/technology-lab"),
    ("Wired", "https://www.wired.com/feed/rss"),
    ("MIT Tech Review", "https://www.technologyreview.com/feed/"),
    ("Hacker News", "https://hnrss.org/frontpage"),
    ("VentureBeat", "https://venturebeat.com/feed/"),
    ("ZDNet", "https://www.zdnet.com/news/rss.xml"),
    ("Engadget", "https://www.engadget.com/rss.xml"),
    ("TechRadar", "https://www.techradar.com/rss"),
]

MARKET_TICKERS = {
    "NASDAQ": "^IXIC",
    "S&P 500": "^GSPC",
    "Dow Jones": "^DJI",
    "NIFTY 50": "^NSEI",
    "SENSEX": "^BSESN",
    "NVIDIA": "NVDA",
    "Apple": "AAPL",
    "Microsoft": "MSFT",
    "Google": "GOOGL",
    "Meta": "META",
    "Tesla": "TSLA",
    "Amazon": "AMZN",
    "AMD": "AMD",
    "TSMC": "TSM",
    "Broadcom": "AVGO",
    "Netflix": "NFLX",
    "Infosys": "INFY",
    "TCS": "TCS.NS",
}

TECH_KEYWORDS_TO_TICKERS = {
    "nvidia": ["NVDA"],
    "ai": ["NVDA", "MSFT", "GOOGL", "META"],
    "artificial intelligence": ["NVDA", "MSFT", "GOOGL", "META"],
    "chatgpt": ["MSFT"],
    "openai": ["MSFT"],
    "apple": ["AAPL"],
    "iphone": ["AAPL"],
    "vision pro": ["AAPL"],
    "google": ["GOOGL"],
    "gemini": ["GOOGL"],
    "meta": ["META"],
    "facebook": ["META"],
    "instagram": ["META"],
    "whatsapp": ["META"],
    "tesla": ["TSLA"],
    "microsoft": ["MSFT"],
    "copilot": ["MSFT"],
    "amazon": ["AMZN"],
    "aws": ["AMZN"],
    "cloud": ["AMZN", "MSFT", "GOOGL"],
    "semiconductor": ["NVDA", "AMD", "TSM", "AVGO"],
    "chip": ["NVDA", "AMD", "TSM", "AVGO"],
    "amd": ["AMD"],
    "tsmc": ["TSM"],
    "broadcom": ["AVGO"],
    "netflix": ["NFLX"],
    "infosys": ["INFY"],
    "tcs": ["TCS.NS"],
    "cybersecurity": ["CRWD", "PANW"],
    "quantum": ["GOOGL", "IBM"],
    "ev": ["TSLA"],
    "electric vehicle": ["TSLA"],
    "robot": ["TSLA", "NVDA"],
    "autonomous": ["TSLA", "GOOGL"],
    "llm": ["NVDA", "MSFT", "GOOGL", "META"],
    "gpu": ["NVDA", "AMD"],
    "data center": ["NVDA", "AVGO", "AMZN", "MSFT"],
}

SENTIMENT_POSITIVE = [
    "surge", "soar", "rally", "gain", "jump", "record", "beat", "profit",
    "growth", "breakthrough", "launch", "innovative", "upgrade", "boost",
    "strong", "bullish", "outperform", "exceed", "positive", "success",
]
SENTIMENT_NEGATIVE = [
    "crash", "fall", "drop", "decline", "loss", "cut", "layoff", "fire",
    "down", "bearish", "miss", "fail", "concern", "risk", "warning",
    "hack", "breach", "lawsuit", "antitrust", "regulation", "fine",
]


def analyze_sentiment(text):
    text_lower = text.lower()
    pos_count = sum(1 for w in SENTIMENT_POSITIVE if w in text_lower)
    neg_count = sum(1 for w in SENTIMENT_NEGATIVE if w in text_lower)
    if pos_count > neg_count:
        return "bullish"
    elif neg_count > pos_count:
        return "bearish"
    return "neutral"


def fetch_news():
    articles = []
    for source_name, feed_url in TECH_RSS_FEEDS:
        try:
            feed = feedparser.parse(feed_url)
            for entry in feed.entries[:8]:
                published = ""
                if hasattr(entry, "published_parsed") and entry.published_parsed:
                    published = time.strftime("%Y-%m-%d %H:%M", entry.published_parsed)
                elif hasattr(entry, "updated_parsed") and entry.updated_parsed:
                    published = time.strftime("%Y-%m-%d %H:%M", entry.updated_parsed)

                summary = ""
                if hasattr(entry, "summary"):
                    soup = BeautifulSoup(entry.summary, "html.parser")
                    summary = soup.get_text()[:400]

                title = entry.get("title", "No Title")
                full_text = title + " " + summary
                related_tickers = find_related_tickers(full_text)
                sentiment = analyze_sentiment(full_text)

                articles.append({
                    "title": title,
                    "link": entry.get("link", ""),
                    "source": source_name,
                    "published": published,
                    "summary": summary,
                    "related_tickers": related_tickers,
                    "sentiment": sentiment,
                })
        except Exception as e:
            print(f"Error fetching {source_name}: {e}")

    articles.sort(key=lambda x: x["published"], reverse=True)
    return articles[:60]


def find_related_tickers(text):
    text_lower = text.lower()
    tickers = set()
    for keyword, ticker_list in TECH_KEYWORDS_TO_TICKERS.items():
        if keyword in text_lower:
            tickers.update(ticker_list)
    return list(tickers)[:5]


def fetch_market_data():
    market_data = {}
    for name, ticker in MARKET_TICKERS.items():
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(period="5d")
            if len(hist) >= 2:
                prev_close = hist["Close"].iloc[-2]
                current = hist["Close"].iloc[-1]
                change = current - prev_close
                change_pct = (change / prev_close) * 100
                sparkline = [round(float(p), 2) for p in hist["Close"].tolist()]
                market_data[name] = {
                    "ticker": ticker,
                    "price": round(float(current), 2),
                    "change": round(float(change), 2),
                    "change_pct": round(float(change_pct), 2),
                    "sparkline": sparkline,
                }
            elif len(hist) == 1:
                current = hist["Close"].iloc[-1]
                market_data[name] = {
                    "ticker": ticker,
                    "price": round(float(current), 2),
                    "change": 0,
                    "change_pct": 0,
                    "sparkline": [round(float(current), 2)],
                }
        except Exception as e:
            print(f"Error fetching {name} ({ticker}): {e}")
    return market_data


def compute_trending_topics(articles):
    word_freq = Counter()
    ignore_words = {
        "the", "and", "for", "with", "that", "this", "from", "are", "was",
        "has", "have", "will", "can", "new", "its", "you", "your", "all",
        "but", "not", "how", "what", "why", "who", "when", "more", "about",
        "just", "than", "into", "been", "also", "could", "would", "their",
        "which", "other", "some", "may", "say", "says", "said", "like",
        "over", "after", "most", "out", "being", "first", "get", "one",
    }
    for article in articles:
        words = article["title"].lower().split()
        for word in words:
            clean = "".join(c for c in word if c.isalnum())
            if len(clean) > 3 and clean not in ignore_words:
                word_freq[clean] += 1
    return [{"topic": w, "count": c} for w, c in word_freq.most_common(15)]


def compute_impact_summary(articles, market_data):
    ticker_sentiment = {}
    for article in articles:
        for ticker in article.get("related_tickers", []):
            if ticker not in ticker_sentiment:
                ticker_sentiment[ticker] = {"bullish": 0, "bearish": 0, "neutral": 0}
            ticker_sentiment[ticker][article["sentiment"]] += 1

    impact = []
    for ticker, sentiments in ticker_sentiment.items():
        name = next((n for n, t in MARKET_TICKERS.items() if t == ticker), ticker)
        market_info = market_data.get(name, {})
        total = sentiments["bullish"] + sentiments["bearish"] + sentiments["neutral"]
        if total > 0:
            impact.append({
                "ticker": ticker,
                "name": name,
                "news_count": total,
                "bullish": sentiments["bullish"],
                "bearish": sentiments["bearish"],
                "neutral": sentiments["neutral"],
                "market_change": market_info.get("change_pct", 0),
                "price": market_info.get("price", 0),
            })
    impact.sort(key=lambda x: x["news_count"], reverse=True)
    return impact[:10]


def refresh_data():
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Refreshing data...")
    news = fetch_news()
    market = fetch_market_data()
    trending = compute_trending_topics(news)
    impact = compute_impact_summary(news, market)

    data = {
        "news": news,
        "market": market,
        "trending": trending,
        "impact": impact,
        "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    DATA_FILE.write_text(json.dumps(data, indent=2))
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Data refreshed. "
          f"{len(news)} articles, {len(market)} tickers.")


def get_cached_data():
    if DATA_FILE.exists():
        return json.loads(DATA_FILE.read_text())
    return {"news": [], "market": {}, "trending": [], "impact": [], "last_updated": "Never"}


@app.route("/")
def index():
    data = get_cached_data()
    return render_template("index.html", data=data)


@app.route("/api/data")
def api_data():
    return jsonify(get_cached_data())


@app.route("/api/news")
def api_news():
    data = get_cached_data()
    source = request.args.get("source", "")
    sentiment = request.args.get("sentiment", "")
    search = request.args.get("q", "").lower()

    articles = data.get("news", [])
    if source:
        articles = [a for a in articles if a["source"] == source]
    if sentiment:
        articles = [a for a in articles if a["sentiment"] == sentiment]
    if search:
        articles = [a for a in articles if search in a["title"].lower() or search in a.get("summary", "").lower()]

    return jsonify({"news": articles, "total": len(articles)})


@app.route("/api/refresh", methods=["POST"])
def api_refresh():
    threading.Thread(target=refresh_data).start()
    return jsonify({"status": "refreshing"})


if __name__ == "__main__":
    if not DATA_FILE.exists():
        refresh_data()

    scheduler = BackgroundScheduler()
    scheduler.add_job(refresh_data, "interval", minutes=30)
    scheduler.start()

    app.run(debug=True, port=5050, use_reloader=False)
