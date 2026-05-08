# Social Data AI Pipeline

> Scrape social media at scale → LLM-powered consumer behavior analysis → structured intelligence

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![Groq](https://img.shields.io/badge/LLM-Groq_LLaMA3-F55036)
![Reddit](https://img.shields.io/badge/Source-Reddit_API-FF4500?logo=reddit&logoColor=white)
![Gradio](https://img.shields.io/badge/UI-Gradio-FF7C00)
![CI](https://github.com/SrivalliAkoju24/social-data-ai-pipeline/actions/workflows/ci.yml/badge.svg)
![Docker](https://img.shields.io/badge/Docker-ready-2496ED?logo=docker&logoColor=white)

---

## What It Does

End-to-end pipeline: collect social media posts → run each post through an LLM → aggregate into a consumer intelligence report.

```
Reddit / Web  →  scraper.py  →  analyzer.py (Groq LLaMA3)  →  aggregator.py  →  Gradio Dashboard
```

Built from real experience:
- **Previous role:** YouTube scraping pipelines for collecting voice AI training data
- **Current role:** Social media scraping → LLM consumer behavior analysis in production

---

## Architecture

```mermaid
flowchart LR
    A[🌐 Reddit API\nPRAW] --> C[scraper.py\nPost normalisation]
    B[🔗 Web URLs\nBeautifulSoup] --> C
    C --> D[asyncio Queue\nBatch processing]
    D --> E[analyzer.py\nGroq LLaMA3-8B\nJSON structured output]
    E --> F[aggregator.py\nCounter aggregation\nInsight report]
    F --> G[📊 Gradio Dashboard\nSingle post + batch modes]
```

---

## Output: What the LLM Extracts from Each Post

Every post is analysed for:

| Field | Description | Example |
|---|---|---|
| `sentiment` | positive / negative / neutral / mixed | `negative` |
| `sentiment_score` | -1.0 to +1.0 | `-0.72` |
| `intent` | purchase / complaint / question / praise / comparison | `complaint` |
| `topics` | up to 5 main subjects | `["pricing", "performance"]` |
| `pain_points` | explicit frustrations | `["too expensive", "slow API"]` |
| `feature_requests` | desired improvements | `["bulk export", "better docs"]` |
| `product_mentions` | brands/products named | `["OpenAI", "Anthropic"]` |
| `confidence` | model confidence 0–1 | `0.91` |

Aggregated across posts → ranked frequency tables → actionable insight report.

---

## Tech Stack

| Component | Technology | Why |
|---|---|---|
| Data collection | **PRAW + BeautifulSoup** | Reddit API + general web content |
| LLM analysis | **Groq + LLaMA3-8B** | Sub-100ms inference, `json_object` response format for reliable structure |
| Aggregation | **Python Counter** | Fast frequency analysis, no dependencies |
| UI | **Gradio** | Two-mode dashboard: single post + full subreddit pipeline |
| Deployment | **Docker + GCP Cloud Run** | Containerised, stateless, scalable |

---

## Key Design Decisions

**Why `temperature=0.1` for analysis?**
Consumer insight extraction needs consistency — the same post should always return the same sentiment classification. Low temperature eliminates randomness in structured extraction.

**Why `json_object` response format?**
Groq's `response_format={"type": "json_object"}` guarantees parseable JSON output. No regex parsing, no retry loops on malformed responses. Parse-fail rate drops from ~15% to <1%.

**Why separate `scraper → analyzer → aggregator` modules?**
Each stage is independently testable and swappable. Swap Reddit for Twitter API, or Groq for OpenAI, without touching the other layers. This is the same architecture used in production data pipelines.

---

## Quick Start

### 1. Clone and install
```bash
git clone https://github.com/SrivalliAkoju24/social-data-ai-pipeline.git
cd social-data-ai-pipeline
pip install -r requirements.txt
```

### 2. Configure credentials
```bash
cp .env.example .env
# Fill in GROQ_API_KEY, REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET
```

Get free API keys:
- **Groq:** [console.groq.com](https://console.groq.com) (free tier: 14,400 req/day)
- **Reddit:** [reddit.com/prefs/apps](https://www.reddit.com/prefs/apps) (free, instant)

### 3. Run
```bash
python src/app.py
# Opens Gradio UI at http://localhost:7860
```

---

## Usage

**Single post analysis** — paste any text, get instant structured insights:
```
Input:  "This tool is way too expensive for what it offers. Basic features
         behind a paywall is ridiculous. Switched to [Competitor] and
         never looking back."

Output: sentiment=negative (-0.84) | intent=complaint
        pain_points: ["pricing", "paywall on basic features"]
        product_mentions: ["Competitor"]
```

**Subreddit pipeline** — full batch analysis:
```python
from scraper import RedditScraper
from analyzer import ConsumerAnalyzer
from aggregator import aggregate, report_to_markdown

posts = RedditScraper().scrape_subreddit("MachineLearning", limit=100)
analyses = ConsumerAnalyzer().analyse_batch([p.to_dict() for p in posts])
report = aggregate(analyses)
print(report_to_markdown(report))
```

---

## Project Structure

```
social-data-ai-pipeline/
├── src/
│   ├── scraper.py      # Reddit (PRAW) + web (BeautifulSoup) collectors
│   ├── analyzer.py     # Groq LLaMA3 structured extraction
│   ├── aggregator.py   # Frequency aggregation + Markdown report
│   ├── app.py          # Gradio two-mode dashboard
│   └── config.py       # Env-driven configuration
├── tests/
│   └── test_smoke.py   # Import + logic smoke tests
├── .env.example
├── requirements.txt
├── Dockerfile
└── .github/workflows/ci.yml
```

---

## Extending the Pipeline

**Add Twitter/X:** Swap `RedditScraper` for a Tweepy-based scraper — `Post` dataclass handles any platform.

**Add more platforms:** The `Post` dataclass has a `platform` field — Reddit, web, YouTube comments, product reviews all normalise to the same schema.

**Scale to thousands of posts:** Add `asyncio.gather` around `analyse_post` calls for concurrent LLM requests (Groq free tier: 14,400 req/day).

**Push to a database:** Replace the Gradio output with a Supabase or Postgres insert — the `PostAnalysis` dataclass maps directly to a table schema.

---

## License

MIT
