"""
aggregator.py — Aggregate individual post analyses into actionable consumer insights.

Takes a list of PostAnalysis objects and produces a summary report:
top pain points, trending topics, sentiment distribution, feature request frequency.
"""

import logging
from collections import Counter
from dataclasses import dataclass

from analyzer import PostAnalysis

logger = logging.getLogger(__name__)


@dataclass
class InsightReport:
    """Aggregated consumer intelligence report across all analysed posts."""
    total_posts: int
    sentiment_distribution: dict[str, int]   # {"positive": 40, "negative": 30, ...}
    avg_sentiment_score: float               # -1.0 to 1.0
    top_topics: list[tuple[str, int]]        # [("price", 45), ("performance", 32), ...]
    top_pain_points: list[tuple[str, int]]
    top_feature_requests: list[tuple[str, int]]
    top_product_mentions: list[tuple[str, int]]
    intent_distribution: dict[str, int]      # {"complaint": 25, "purchase": 18, ...}
    top_k: int = 10


def aggregate(analyses: list[PostAnalysis], top_k: int = 10) -> InsightReport:
    """
    Aggregate multiple PostAnalysis results into a single insight report.

    Args:
        analyses: list of PostAnalysis objects from ConsumerAnalyzer
        top_k: number of top items to include in each category

    Returns:
        InsightReport with aggregated consumer insights
    """
    if not analyses:
        logger.warning("No analyses to aggregate.")
        return InsightReport(
            total_posts=0,
            sentiment_distribution={},
            avg_sentiment_score=0.0,
            top_topics=[],
            top_pain_points=[],
            top_feature_requests=[],
            top_product_mentions=[],
            intent_distribution={},
            top_k=top_k,
        )

    # Sentiment distribution
    sentiment_counts = Counter(a.sentiment for a in analyses)
    avg_sentiment = sum(a.sentiment_score for a in analyses) / len(analyses)

    # Intent distribution
    intent_counts = Counter(a.intent for a in analyses)

    # Frequency counts for list fields
    all_topics = [t for a in analyses for t in a.topics]
    all_pain_points = [p for a in analyses for p in a.pain_points]
    all_feature_requests = [f for a in analyses for f in a.feature_requests]
    all_product_mentions = [m for a in analyses for m in a.product_mentions]

    report = InsightReport(
        total_posts=len(analyses),
        sentiment_distribution=dict(sentiment_counts),
        avg_sentiment_score=round(avg_sentiment, 3),
        top_topics=Counter(all_topics).most_common(top_k),
        top_pain_points=Counter(all_pain_points).most_common(top_k),
        top_feature_requests=Counter(all_feature_requests).most_common(top_k),
        top_product_mentions=Counter(all_product_mentions).most_common(top_k),
        intent_distribution=dict(intent_counts),
        top_k=top_k,
    )

    logger.info(
        f"Aggregated {len(analyses)} posts | avg sentiment: {avg_sentiment:.2f} | "
        f"top topic: {report.top_topics[0] if report.top_topics else 'N/A'}"
    )
    return report


def report_to_markdown(report: InsightReport, title: str = "Consumer Insights Report") -> str:
    """Format an InsightReport as a readable Markdown string."""
    sentiment_pct = {
        k: f"{v}/{report.total_posts} ({v/report.total_posts*100:.0f}%)"
        for k, v in report.sentiment_distribution.items()
    }

    def fmt_list(items: list[tuple[str, int]]) -> str:
        return "\n".join(f"- **{item}** ({count}x)" for item, count in items) or "_None found_"

    return f"""# {title}

**Posts analysed:** {report.total_posts}
**Average sentiment score:** {report.avg_sentiment_score:+.2f} (range: -1.0 negative → +1.0 positive)

## Sentiment Distribution
{chr(10).join(f"- {k}: {v}" for k, v in sentiment_pct.items())}

## Intent Distribution
{chr(10).join(f"- {k}: {v}" for k, v in report.intent_distribution.items())}

## Top Topics
{fmt_list(report.top_topics)}

## Top Pain Points
{fmt_list(report.top_pain_points)}

## Top Feature Requests
{fmt_list(report.top_feature_requests)}

## Top Product Mentions
{fmt_list(report.top_product_mentions)}
"""
