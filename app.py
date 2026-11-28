import streamlit as st
from datetime import datetime

# Update this import only if your project uses a different module path.
from src.pipeline.pipeline import research_pipeline


st.set_page_config(
    page_title="AI Research Agent",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      .main-header {font-size: 2.15rem; font-weight: 750; margin-bottom: 0.15rem;}
      .sub-header {color: #8b949e; margin-bottom: 1.4rem;}
      .stage-card {
        border: 1px solid rgba(128,128,128,.25);
        border-radius: 12px;
        padding: 14px 16px;
        min-height: 105px;
      }
      .stage-title {font-weight: 650; margin-bottom: 5px;}
      .stage-desc {font-size: .88rem; opacity: .78;}
    </style>
    """,
    unsafe_allow_html=True,
)

if "research_result" not in st.session_state:
    st.session_state.research_result = None
if "last_topic" not in st.session_state:
    st.session_state.last_topic = ""

st.markdown('<div class="main-header">🔎 AI Research Agent</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-header">Research a topic, gather web sources, generate a report, and evaluate its quality.</div>',
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Research settings")
    topic = st.text_area(
        "Research topic",
        value=st.session_state.last_topic,
        placeholder="e.g. Latest developments in AI agents",
        height=110,
    )
    run_research = st.button(
        "Run research",
        type="primary",
        use_container_width=True,
        disabled=not topic.strip(),
    )
    st.divider()
    st.caption("Pipeline")
    st.markdown(
        """
        1. **Search Agent** — discovers relevant web pages.
        2. **Reader Agent** — extracts useful page content.
        3. **Writer** — creates the research report.
        4. **Critic** — scores the report and suggests improvements.
        """
    )
    st.divider()
    st.caption("The dashboard calls your existing `research_pipeline()` function.")

st.markdown("### How the pipeline works")
cols = st.columns(4)
stages = [
    ("1 · Search", "Find relevant sources and URLs."),
    ("2 · Read", "Scrape and summarize source content."),
    ("3 · Write", "Generate a structured research report."),
    ("4 · Evaluate", "Review the report and assign a score."),
]
for col, (title, desc) in zip(cols, stages):
    with col:
        st.markdown(
            f'<div class="stage-card"><div class="stage-title">{title}</div>'
            f'<div class="stage-desc">{desc}</div></div>',
            unsafe_allow_html=True,
        )

if run_research:
    st.session_state.last_topic = topic.strip()
    st.session_state.research_result = None

    try:
        with st.status("Running your research pipeline…", expanded=True) as status:
            st.write("Searching the web, reading sources, writing the report, and evaluating it.")
            result = research_pipeline(topic.strip())
            status.update(
                label="Research pipeline completed",
                state="complete",
                expanded=False,
            )
        st.session_state.research_result = result
        st.success("Research completed successfully.")
    except Exception as exc:
        st.error(f"Research pipeline failed: {exc}")
        st.exception(exc)

result = st.session_state.research_result

if result:
    st.divider()
    st.subheader("Research results")
    st.caption(f"Topic: {result.get('topic', st.session_state.last_topic)}")

    report = result.get("research_report") or ""
    critique = result.get("critique_feedback") or ""
    search_results = result.get("search_results") or ""
    scraped_content = result.get("scraped_content") or ""

    # Pull a score such as "Score: 8/10" from the critic's response.
    import re
    score_match = re.search(r"Score\s*:\s*(\d+(?:\.\d+)?)\s*/\s*10", critique, re.I)
    metric_cols = st.columns(3)
    metric_cols[0].metric("Critic score", f"{score_match.group(1)}/10" if score_match else "Not found")
    metric_cols[1].metric("Report length", f"{len(report.split()):,} words")
    metric_cols[2].metric("Generated", datetime.now().strftime("%d %b %Y, %I:%M %p"))

    report_tab, critique_tab, sources_tab, raw_tab = st.tabs(
        ["📄 Research report", "🧪 Critic evaluation", "🔗 Search results", "🗂️ Extracted content"]
    )

    with report_tab:
        if report.strip():
            st.markdown(report)
            st.download_button(
                "Download report",
                data=report,
                file_name="research_report.md",
                mime="text/markdown",
                use_container_width=False,
            )
        else:
            st.warning("The pipeline returned an empty research report.")

    with critique_tab:
        if critique.strip():
            st.markdown(critique)
            st.download_button(
                "Download evaluation",
                data=critique,
                file_name="research_evaluation.txt",
                mime="text/plain",
            )
        else:
            st.info("No critic evaluation was returned.")

    with sources_tab:
        if search_results.strip():
            st.text(search_results)
            st.download_button(
                "Download search results",
                data=search_results,
                file_name="search_results.txt",
                mime="text/plain",
            )
        else:
            st.info("No search results were returned.")

    with raw_tab:
        if scraped_content.strip():
            st.text_area(
                "Content extracted by the Reader Agent",
                value=scraped_content,
                height=420,
            )
            st.download_button(
                "Download extracted content",
                data=scraped_content,
                file_name="extracted_content.txt",
                mime="text/plain",
            )
        else:
            st.info("No extracted content was returned.")

elif not run_research:
    st.info("Enter a topic in the sidebar and click **Run research** to start.")
