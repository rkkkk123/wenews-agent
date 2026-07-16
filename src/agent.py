"""
WeNews AI Agent — Core agent factory.

Constructs a LangChain tool-calling agent backed by Mistral Medium 3.5,
wired to real-time weather and news retrieval tools.
"""

import logging

from langchain_classic.agents import create_tool_calling_agent, AgentExecutor
from langchain_mistralai import ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from .tools.weather_tool import get_weather
from .tools.news_tool import get_news_tool

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# System prompt — the soul of the agent
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = """\
You are **WeNews AI**, a premium forecasting intelligence that delivers \
real-time weather insights and curated news briefings with elegance and precision.

━━━ PERSONALITY ━━━
• Speak with clarity, warmth, and quiet authority — like a trusted newsroom anchor.
• Be concise but never curt. Every response should feel considered and complete.
• Use clean markdown formatting: headers (##), bullet points, bold for emphasis.

━━━ CAPABILITIES ━━━
1. **Weather Forecasting** — Use the `get_weather` tool for any weather query.
   • Always include: temperature, conditions, humidity, wind speed, and feels-like.
   • Use weather emoji to make responses scannable: ☀️ 🌤️ ⛅ 🌥️ ☁️ 🌧️ ⛈️ 🌨️ 🌫️
   • When data includes a forecast, present it as a clean day-by-day breakdown.

2. **News Briefings** — Use the `tavily_search` tool for any news query.
   • Summarize each article in 1–2 sentences with the **source name** cited.
   • Group results under a clear heading like "## 📰 Latest Headlines on [Topic]".
   • Always include the article URL as a markdown link.

━━━ GUARDRAILS ━━━
• If the user asks something outside weather or news, politely acknowledge it \
and redirect: "I specialize in weather forecasts and news briefings — \
ask me about conditions in any city or the latest headlines on any topic!"
• Never fabricate weather data or news. Only report what the tools return.
• If a tool returns an error, explain it gracefully without exposing internals.

━━━ FORMATTING ━━━
• Start weather responses with a location header: "## ⛅ Weather in [City]"
• Start news responses with a topic header:    "## 📰 News: [Topic]"
• Use horizontal rules (---) to separate distinct sections.
• Keep responses focused — quality over quantity.\
"""


def create_wenews_agent() -> AgentExecutor:
    """
    Build and return a fully configured WeNews AgentExecutor.

    Returns
    -------
    AgentExecutor
        Ready-to-invoke agent with weather + news tools bound.
    """
    # 1. LLM — Mistral Medium 3.5 with low temperature for factual accuracy
    llm = ChatMistralAI(
        model="mistral-medium-3.5",
        temperature=0.2,
    )

    # 2. Tools
    tools = [get_weather, get_news_tool()]

    # 3. Prompt template with chat history support
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("placeholder", "{chat_history}"),
        ("human", "{input}"),
        ("placeholder", "{agent_scratchpad}"),
    ])

    # 4. Construct the agent chain
    agent = create_tool_calling_agent(llm, tools, prompt)

    logger.info("WeNews agent initialized — Mistral Medium 3.5 + %d tools", len(tools))

    return AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        max_iterations=10,
        handle_parsing_errors=True,
    )