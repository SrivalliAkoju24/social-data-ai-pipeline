"""
analyzer.py — LLM-powered consumer behavior analysis.

Takes scraped posts and extracts structured consumer insights:
sentiment, pain points, feature requests, intent signals, and themes.
"""

import json
import logging
from dataclasses import dataclass
from typing import Optional

from groq import Groq

import config

logger = logging.getLogger(__name__)


@dataclass
class PostAnalysis:
    """Structured consumer insights extracted from a single post."""
    post_id: str
    sentiment: str                  # positive | negative | neutral | mixed
    sentiment_score: float          # -1.0 to 1.0
    intent: str                     # purchase | complaint | question | praise | comparison
    topics: list[str]               # main topics discussed
    pain_points: list[str]          # problems/frustrations mentioned
    feature_requests: list[str]     # desired features/improvements
    product_mentions: list[str]     # brands/products mentioned
    summary: str                    # 1-2 sentence summary
    confidence: float               # 0.0 to 1.0


ANALYSIS_SYSTEM_PROMPT = """You are a consumer behavior analyst. Extract structured insights from social media posts.

Return ONLY valid JSON matching this exact schema — no explanation, no markdown:
{
  "sentiment": "positive|negative|neutral|mixed",
  "sentiment_score": <float -1.0 to 1.0>,
  "intent": "purchase|complaint|question|praise|comparison|other",
  "topics": ["topic1", "topic2"],
  "pain_points": ["pain1", "pain2"],
  "feature_requests": ["req1", "req2"],
  "product_mentions": ["brand1", "brand2"],
  "summary": "1-2 sentence summary of the post",
  "confidence": <float 0.0 to 1.0>
}

Rules:
- topics: up to 5 main subjects
- pain_points: specific frustrations or problems mentioned (empty list if none)
- feature_requests: explicit or implicit product/service improvement desires (empty list if none)
- product_mentions: brand names, product names, company names (empty list if none)
- confidence: how confident you are in this analysis (1.0 = very clear text)"""


class ConsumerAnalyzer:
    """Analyses social media posts for consumer behavior signals using Groq + LLaMA3."""

    def __init__(self):
        self.client = Groq(api_key=config.GROQ_API_KEY)
        logger.info("Consumer analyzer initialised with Groq.")

    def analyse_post(self, post_id: str, text: str) -> Optional[PostAnalysis]:
        """
        Extract consumer insights from a single post.

        Args:
            post_id: unique identifier for the post
            text: the post content to analyse

        Returns:
            PostAnalysis dataclass or None if parsing fails
        """
        # Truncate to model context limit
        truncated = text[:3000] if len(text) > 3000 else text

        try:
            response = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": ANALYSIS_SYSTEM_PROMPT},
                    {"role": "user", "content": truncated},
                ],
                model=config.GROQ_MODEL,
                temperature=0.1,   # Low temp for consistent structured output
                max_tokens=512,
                response_format={"type": "json_object"},
            )

            raw = response.choices[0].message.content.strip()
            data = json.loads(raw)

            return PostAnalysis(
                post_id=post_id,
                sentiment=data.get("sentiment", "neutral"),
                sentiment_score=float(data.get("sentiment_score", 0.0)),
                intent=data.get("intent", "other"),
                topics=data.get("topics", []),
                pain_points=data.get("pain_points", []),
                feature_requests=data.get("feature_requests", []),
                product_mentions=data.get("product_mentions", []),
                summary=data.get("summary", ""),
                confidence=float(data.get("confidence", 0.5)),
            )

        except json.JSONDecodeError as e:
            logger.error(f"JSON parse error for post {post_id}: {e}")
            return None
        except Exception as e:
            logger.error(f"Analysis failed for post {post_id}: {e}")
            return None

    def analyse_batch(self, posts: list[dict]) -> list[PostAnalysis]:
        """
        Analyse a batch of posts. Returns only successful analyses.

        Args:
            posts: list of post dicts with 'id' and 'text' keys

        Returns:
            List of PostAnalysis objects
        """
        results = []
        for post in posts:
            analysis = self.analyse_post(post["id"], post["text"])
            if analysis:
                results.append(analysis)

        success_rate = len(results) / len(posts) * 100 if posts else 0
        logger.info(f"Analysis complete: {len(results)}/{len(posts)} posts ({success_rate:.1f}% success)")
        return results
