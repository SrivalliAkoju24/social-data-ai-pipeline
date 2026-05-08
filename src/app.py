"""
app.py — Gradio dashboard for social media consumer intelligence.

Exposes two modes:
  1. Analyse a single post (paste text)
  2. Run full pipeline: scrape subreddit → analyse → aggregate → report
"""

import gradio as gr

import config
from scraper import RedditScraper
from analyzer import ConsumerAnalyzer
from aggregator import aggregate, report_to_markdown


analyzer = ConsumerAnalyzer()


def analyse_single_post(text: str) -> tuple[str, str, str, str]:
    """Analyse a single pasted post and return structured insights."""
    if not text.strip():
        return "No text provided.", "", "", ""

    result = analyzer.analyse_post("manual_input", text)
    if not result:
        return "Analysis failed. Check your GROQ_API_KEY.", "", "", ""

    sentiment_display = f"{result.sentiment} ({result.sentiment_score:+.2f})"
    pain_points_display = "\n".join(f"• {p}" for p in result.pain_points) or "None detected"
    feature_requests_display = "\n".join(f"• {f}" for f in result.feature_requests) or "None detected"
    summary = f"**Intent:** {result.intent} | **Confidence:** {result.confidence:.0%}\n\n{result.summary}"

    return sentiment_display, pain_points_display, feature_requests_display, summary


def run_reddit_pipeline(subreddit: str, limit: int, sort: str, min_score: int) -> str:
    """Full pipeline: scrape subreddit → LLM analyse → aggregate → markdown report."""
    if not subreddit.strip():
        return "Please enter a subreddit name."

    try:
        scraper = RedditScraper()
        posts = scraper.scrape_subreddit(
            subreddit_name=subreddit.strip(),
            limit=int(limit),
            sort=sort,
            min_score=int(min_score),
        )

        if not posts:
            return f"No posts found in r/{subreddit} matching the criteria."

        post_dicts = [{"id": p.id, "text": p.text} for p in posts]
        analyses = analyzer.analyse_batch(post_dicts)

        if not analyses:
            return "Posts scraped but analysis failed. Check your GROQ_API_KEY."

        report = aggregate(analyses)
        return report_to_markdown(report, title=f"Consumer Insights — r/{subreddit}")

    except Exception as e:
        return f"Pipeline error: {str(e)}"


with gr.Blocks(title="Social Data AI Pipeline", theme=gr.themes.Soft()) as demo:

    gr.Markdown("""
    # 🕷️ Social Data AI Pipeline
    **Scrape social media → LLM analysis → Consumer intelligence**

    Built with Python · Reddit API · Groq LLaMA3
    """)

    with gr.Tab("🔍 Analyse Single Post"):
        gr.Markdown("Paste any social media post text to extract consumer insights.")
        with gr.Row():
            with gr.Column():
                text_input = gr.Textbox(
                    label="Post Text",
                    placeholder="Paste a Reddit post, tweet, review, or any social media text...",
                    lines=8,
                )
                analyse_btn = gr.Button("Analyse", variant="primary")

            with gr.Column():
                sentiment_out = gr.Textbox(label="Sentiment")
                summary_out = gr.Textbox(label="Summary + Intent", lines=3)
                pain_out = gr.Textbox(label="Pain Points", lines=4)
                features_out = gr.Textbox(label="Feature Requests", lines=4)

        analyse_btn.click(
            fn=analyse_single_post,
            inputs=[text_input],
            outputs=[sentiment_out, pain_out, features_out, summary_out],
        )

    with gr.Tab("📊 Reddit Pipeline"):
        gr.Markdown("Scrape a subreddit and run full consumer intelligence analysis.")
        with gr.Row():
            subreddit_input = gr.Textbox(label="Subreddit", placeholder="e.g. MachineLearning", value="AItools")
            sort_input = gr.Dropdown(choices=["hot", "new", "top", "rising"], value="hot", label="Sort")
            limit_input = gr.Slider(minimum=10, maximum=200, value=50, step=10, label="Post Limit")
            min_score_input = gr.Slider(minimum=0, maximum=100, value=10, step=5, label="Min Score")

        run_btn = gr.Button("Run Pipeline", variant="primary")
        report_output = gr.Markdown(label="Insights Report")

        run_btn.click(
            fn=run_reddit_pipeline,
            inputs=[subreddit_input, limit_input, sort_input, min_score_input],
            outputs=[report_output],
        )


if __name__ == "__main__":
    demo.launch(server_port=7860, share=False)
