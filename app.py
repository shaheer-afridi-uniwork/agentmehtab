"""The web page. Run by Streamlit."""
import streamlit as st

from research_agent import run_research

st.set_page_config(page_title="AI Research Agent", page_icon="🔎")
st.title("🔎 AI Research Agent")
st.write("Enter a topic. The agent searches the web and writes a report.")

# The API key comes from Streamlit's secret storage, never from the code.
try:
    api_key = st.secrets["GROQ_API_KEY"]
except (KeyError, FileNotFoundError):
    st.error("GROQ_API_KEY is missing. Add it in your app's Settings → Secrets.")
    st.stop()

topic = st.text_input("Research topic", placeholder="e.g. AI in healthcare", max_chars=200)

if st.button("Generate report", type="primary"):
    if not topic.strip():
        st.warning("Please enter a topic first.")
    else:
        with st.spinner("Researching... this can take a minute or two."):
            try:
                # session_state keeps the report when the page reruns
                st.session_state.report = run_research(topic.strip(), api_key)
                st.session_state.topic = topic.strip()
            except Exception as error:
                st.session_state.pop("report", None)
                st.error(f"Something went wrong: {error}")

if "report" in st.session_state:
    st.subheader(f"Report: {st.session_state.topic}")
    st.markdown(st.session_state.report)
    st.download_button(
        "Download report",
        st.session_state.report,
        file_name="research_report.md",
        mime="text/markdown",
    )
