"""Streamlit UI for the multi-agent research pipeline.

Enter a topic; the search, reader, writer and critic agents run in order and
each one's output is shown as soon as it finishes.

Run with:  uv run streamlit run app.py
"""

import re
import time

import streamlit as st

from src.pipelines.pipelines import run_research_pipeline

st.set_page_config(page_title="Multi-Agent Research", page_icon="🔬", layout="wide")

# (state key from the pipeline, label, description)
AGENTS = [
    ("search_results", "🔎 Search agent", "Finds recent, reliable sources on the web"),
    ("scraped_content", "📄 Reader agent", "Picks the best source and scrapes it"),
    ("report", "✍️ Writer agent", "Writes a structured research report"),
    ("final feedback", "🧐 Critic agent", "Reviews and scores the report"),
]

st.session_state.setdefault("result", None)
st.session_state.setdefault("topic", "")
st.session_state.setdefault("timings", {})


def to_text(value) -> str:
    """Agent messages may come back as a list of content blocks; flatten them."""
    if isinstance(value, list):
        return "\n".join(
            b.get("text", "") if isinstance(b, dict) else str(b) for b in value
        ).strip()
    return str(value or "")


def show_markdown(text: str) -> None:
    # Markdown merges single newlines; a trailing double space keeps lines separate.
    st.markdown(to_text(text).replace("\n", "  \n"))


def critic_score(feedback: str) -> str | None:
    m = re.search(r"Score:\s*(\d+(?:\.\d+)?)\s*/\s*10", to_text(feedback))
    return m.group(1) if m else None


st.title("🔬 Multi-Agent Research")
st.caption("Search → Read → Write → Critique, powered by four cooperating agents.")

with st.form("topic_form"):
    topic = st.text_input("Research topic", placeholder="e.g. Global warming")
    run = st.form_submit_button("Run research", type="primary")

if run and topic.strip():
    topic = topic.strip()
    st.session_state.result = None
    st.session_state.topic = topic
    st.session_state.timings = {}

    st.subheader("Agents at work")
    # Each agent gets a slot: a "waiting" note until it starts, then a live status box.
    slots = {}
    for key, label, desc in AGENTS:
        slots[key] = st.empty()
        slots[key].info(f"{label} — waiting · {desc}", icon="⏳")
    boxes = {}
    labels = {key: label for key, label, _ in AGENTS}
    started = {}

    def on_step(key: str, status: str, output: str | None) -> None:
        if status == "running":
            started[key] = time.time()
            boxes[key] = slots[key].status(f"{labels[key]} — working...", state="running")
        else:
            box = boxes[key]
            secs = time.time() - started.get(key, time.time())
            st.session_state.timings[key] = secs
            box.update(label=f"{labels[key]} — done in {secs:.0f}s",
                       state="complete", expanded=False)
            with box:
                show_markdown(output)

    try:
        st.session_state.result = run_research_pipeline(topic, on_step=on_step)
    except Exception as e:
        for key, label, _ in AGENTS:
            if key in boxes and key not in st.session_state.timings:
                boxes[key].update(label=f"{label} — failed", state="error")
        st.error(f"The pipeline failed: {e}")
        st.stop()

    st.rerun()  # redraw with the finished-results layout below

result = st.session_state.result
if result:
    timings = st.session_state.timings
    st.divider()
    st.header(f"Results: {st.session_state.topic}")

    score = critic_score(result.get("final feedback", ""))
    cols = st.columns(3)
    cols[0].metric("Critic score", f"{score}/10" if score else "—")
    cols[1].metric("Total time", f"{sum(timings.values()):.0f}s")
    cols[2].metric("Agents run", len(AGENTS))

    tabs = st.tabs([label for _, label, _ in AGENTS])
    for tab, (key, label, desc) in zip(tabs, AGENTS):
        with tab:
            note = f" · {timings[key]:.0f}s" if key in timings else ""
            st.caption(desc + note)
            show_markdown(result.get(key, "_No output_"))

    st.download_button(
        "Download report (Markdown)",
        f"# {st.session_state.topic}\n\n{to_text(result.get('report', ''))}\n\n---\n\n"
        f"## Critic review\n\n{to_text(result.get('final feedback', ''))}\n",
        file_name="research_report.md",
        mime="text/markdown",
    )
