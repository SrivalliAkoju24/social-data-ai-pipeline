"""Smoke tests — imports and config structure, no API calls needed."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))


def test_imports():
    import config, scraper, analyzer, aggregator
    assert True


def test_config_attributes():
    import config
    for attr in ["GROQ_API_KEY", "REDDIT_CLIENT_ID", "REDDIT_CLIENT_SECRET", "GROQ_MODEL"]:
        assert hasattr(config, attr), f"Missing config.{attr}"


def test_post_dataclass():
    from scraper import Post
    p = Post(id="1", platform="reddit", text="test", author="user",
             created_at="2026-01-01", url="http://example.com")
    assert p.to_dict()["platform"] == "reddit"


def test_insight_report_aggregation():
    from analyzer import PostAnalysis
    from aggregator import aggregate
    analyses = [
        PostAnalysis("1", "positive", 0.8, "praise", ["AI", "speed"],
                     ["slow startup"], ["dark mode"], ["OpenAI"], "Great tool.", 0.9),
        PostAnalysis("2", "negative", -0.6, "complaint", ["AI", "cost"],
                     ["too expensive", "slow startup"], [], ["Anthropic"], "Too costly.", 0.85),
    ]
    report = aggregate(analyses)
    assert report.total_posts == 2
    assert report.top_pain_points[0][0] == "slow startup"  # appears in both posts
    assert report.avg_sentiment_score == pytest.approx(0.1, abs=0.01)


def test_analyser_functions_exist():
    from analyzer import ConsumerAnalyzer
    assert hasattr(ConsumerAnalyzer, "analyse_post")
    assert hasattr(ConsumerAnalyzer, "analyse_batch")


import pytest
