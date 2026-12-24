# AI Research Agent

A single-agent research app. You give it a topic; it searches DuckDuckGo and writes a sourced report.

**Stack:** CrewAI, Groq (`openai/gpt-oss-120b`), ddgs, Streamlit

## How it works
Streamlit page → CrewAI agent → web search tool → Groq LLM → Markdown report

## Deploy
1. Deploy on Streamlit Community Cloud with `app.py` as the main file and Python 3.12.
2. Add this in Secrets: `GROQ_API_KEY = "your-key"`

## Limitations
- The agent reads short search snippets, not full web pages, so check the sources.
- Free API and search limits can cause temporary errors.
