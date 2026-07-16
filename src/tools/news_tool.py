"""
News Tool — Real-time news search via Tavily.

Configured for news-specific retrieval with advanced search depth
and answer synthesis for comprehensive briefings.
"""

from langchain_tavily import TavilySearch


def get_news_tool() -> TavilySearch:
    """
    Return a Tavily search tool optimised for real-time news retrieval.

    Configuration
    -------------
    - max_results : 5 results for richer coverage
    - topic : "news" — restricts to current news sources
    - include_answer : True — Tavily synthesises a summary answer
    """
    return TavilySearch(
        max_results=5,
        topic="news",
        include_answer=True,
    )