"""The 'brain' of the app: one search tool, one agent, one task."""
import os
from datetime import date

# Turn off CrewAI's usage tracking. Must be set BEFORE importing crewai.
os.environ["CREWAI_DISABLE_TELEMETRY"] = "true"
os.environ["CREWAI_TRACING_ENABLED"] = "false"

from crewai import LLM, Agent, Crew, Process, Task
from crewai.tools import tool
from ddgs import DDGS

MODEL = "groq/openai/gpt-oss-120b"  # "groq/" tells CrewAI which provider to use


@tool("web_search")
def web_search(query: str) -> str:
    """Search the web with DuckDuckGo. Input is a short search query."""
    try:
        results = DDGS().text(query, max_results=4)
    except Exception as error:
        return f"Search failed: {error}"

    if not results:
        return "No results found. Try a different query."

    # Keep results short so we stay inside Groq's tokens-per-minute limit.
    return "\n\n".join(
        f"Title: {r.get('title', '')}\n"
        f"URL: {r.get('href', '')}\n"
        f"Summary: {r.get('body', '')[:300]}"
        for r in results
    )


def run_research(topic: str, api_key: str) -> str:
    llm = LLM(
        model=MODEL,
        api_key=api_key,
        temperature=0.3,         # low = more factual, less creative
        max_tokens=3000,         # maximum length of each reply
        reasoning_effort="low",  # saves tokens
    )

    researcher = Agent(
        role="Research Analyst",
        goal="Write accurate, well-sourced reports",
        backstory="You are a careful researcher. You never invent facts or links.",
        tools=[web_search],
        llm=llm,
        max_iter=5,              # stops the agent from looping forever
        max_rpm=10,              # max requests per minute
        allow_delegation=False,  # there is only one agent
    )

    task = Task(
        description=(
            "Today's date is {today}. Research this topic: {topic}\n"
            "Use web_search 2 or 3 times with different queries. "
            "Base the report only on what the search results say. "
            "If information is missing or sources disagree, say so."
        ),
        expected_output=(
            "A Markdown report of 500-700 words with: a title, Introduction, "
            "Key Findings, Challenges or Limitations, Conclusion, and Sources "
            "(only URLs that appeared in the search results)."
        ),
        agent=researcher,
    )

    crew = Crew(agents=[researcher], tasks=[task], process=Process.sequential)
    result = crew.kickoff(inputs={"topic": topic, "today": date.today().isoformat()})
    return result.raw
