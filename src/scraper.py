"""
scraper.py — Multi-platform social media data collector.

Supports Reddit (via PRAW) and web content (via BeautifulSoup/requests).
Outputs a normalised list of post dicts ready for LLM analysis.
"""

import logging
import time
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

import praw
import requests
from bs4 import BeautifulSoup

import config

logger = logging.getLogger(__name__)


@dataclass
class Post:
    """Normalised social media post across platforms."""
    id: str
    platform: str
    text: str
    author: str
    created_at: str
    url: str
    score: int = 0
    num_comments: int = 0
    metadata: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "platform": self.platform,
            "text": self.text,
            "author": self.author,
            "created_at": self.created_at,
            "url": self.url,
            "score": self.score,
            "num_comments": self.num_comments,
            "metadata": self.metadata,
        }


class RedditScraper:
    """Scrapes posts and comments from Reddit subreddits."""

    def __init__(self):
        self.reddit = praw.Reddit(
            client_id=config.REDDIT_CLIENT_ID,
            client_secret=config.REDDIT_CLIENT_SECRET,
            user_agent=config.REDDIT_USER_AGENT,
        )
        logger.info("Reddit scraper initialised.")

    def scrape_subreddit(
        self,
        subreddit_name: str,
        limit: int = 100,
        sort: str = "hot",
        min_score: int = 10,
    ) -> list[Post]:
        """
        Scrape top-level posts from a subreddit.

        Args:
            subreddit_name: e.g. "MachineLearning", "AItools"
            limit: number of posts to fetch (max 1000)
            sort: "hot" | "new" | "top" | "rising"
            min_score: filter out posts below this score

        Returns:
            List of normalised Post objects
        """
        posts = []
        subreddit = self.reddit.subreddit(subreddit_name)
        listing = getattr(subreddit, sort)(limit=limit)

        for submission in listing:
            if submission.score < min_score:
                continue
            if not submission.selftext and not submission.title:
                continue

            text = f"{submission.title}\n\n{submission.selftext}".strip()
            posts.append(Post(
                id=submission.id,
                platform="reddit",
                text=text,
                author=str(submission.author),
                created_at=datetime.utcfromtimestamp(submission.created_utc).isoformat(),
                url=f"https://reddit.com{submission.permalink}",
                score=submission.score,
                num_comments=submission.num_comments,
                metadata={"subreddit": subreddit_name, "flair": submission.link_flair_text},
            ))

        logger.info(f"Scraped {len(posts)} posts from r/{subreddit_name}")
        return posts


class WebScraper:
    """Scrapes text content from web pages."""

    HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
    }

    def scrape_url(self, url: str, timeout: int = 10) -> Optional[Post]:
        """
        Scrape text content from a single URL.

        Args:
            url: target URL
            timeout: request timeout in seconds

        Returns:
            Post object or None if scraping fails
        """
        try:
            response = requests.get(url, headers=self.HEADERS, timeout=timeout)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")

            # Remove script/style noise
            for tag in soup(["script", "style", "nav", "footer", "header"]):
                tag.decompose()

            title = soup.find("title")
            title_text = title.get_text(strip=True) if title else ""

            # Extract main content paragraphs
            paragraphs = soup.find_all("p")
            body = " ".join(p.get_text(strip=True) for p in paragraphs if len(p.get_text(strip=True)) > 50)

            if not body:
                return None

            return Post(
                id=url,
                platform="web",
                text=f"{title_text}\n\n{body}",
                author="unknown",
                created_at=datetime.utcnow().isoformat(),
                url=url,
                metadata={"title": title_text},
            )

        except Exception as e:
            logger.error(f"Failed to scrape {url}: {e}")
            return None

    def scrape_urls(self, urls: list[str], delay: float = 1.0) -> list[Post]:
        """Scrape multiple URLs with a polite delay between requests."""
        posts = []
        for url in urls:
            post = self.scrape_url(url)
            if post:
                posts.append(post)
            time.sleep(delay)
        logger.info(f"Scraped {len(posts)}/{len(urls)} URLs successfully")
        return posts
