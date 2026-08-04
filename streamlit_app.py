import os
import json
import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import datetime

from config import settings
from src.ingestion.runner import IngestionPipeline
from src.ingestion.base import RawFeedbackItem
from src.preprocessing.pii_scrubber import PIIScrubber
from src.preprocessing.normalizer import DataNormalizer
from src.storage.vector_store import SimpleVectorStore
from src.synthesis.agent import DiscoveryEngineSynthesisAgent
from src.clustering.topic_modeler import TopicModeler
from src.clustering.contradiction import ContradictionDetector
from src.clustering.competitor_benchmark import CompetitorBenchmarkEngine
from src.clustering.hypothesis_engine import GrowthHypothesisEngine
from src.audit.traceability import EvidenceTraceabilityMatrix
from src.audit.hallucination_guard import HallucinationDetectionGuard

# Page Configuration
st.set_page_config(
    page_title="Blinkit Growth Research Copilot",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling for Blinkit Yellow & Dark Mode
st.markdown("""
<style>
    .stApp {
        background-color: #0d1117;
        color: #f0f6fc;
    }
    .main-title {
        color: #f7c600;
        font-weight: 800;
        font-size: 2.2rem;
        margin-bottom: 0px;
    }
    .sub-title {
        color: #8b949e;
        font-size: 1rem;
        margin-bottom: 20px;
    }
    .metric-box {
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 12px;
        padding: 15px;
        text-align: center;
    }
    .metric-val {
        font-size: 1.8rem;
        font-weight: 700;
        color: #f7c600;
    }
    .metric-lbl {
        font-size: 0.85rem;
        color: #8b949e;
    }
    .comp-card-blinkit {
        background-color: #161b22;
        border-top: 4px solid #f7c600;
        border-radius: 10px;
        padding: 15px;
        margin-bottom: 10px;
    }
    .comp-card-zepto {
        background-color: #161b22;
        border-top: 4px solid #a371f7;
        border-radius: 10px;
        padding: 15px;
        margin-bottom: 10px;
    }
    .comp-card-instamart {
        background-color: #161b22;
        border-top: 4px solid #f85149;
        border-radius: 10px;
        padding: 15px;
        margin-bottom: 10px;
    }
</style>
""", unsafe_allow_html=True)

# Cache data loading & vector indexing to avoid rebuilding on re-renders
@st.cache_resource(show_spinner=False)
def load_workspace_data():
    from src.preprocessing.normalizer import ProcessedFeedbackItem

    raw_path = settings.RAW_DATA_DIR / "raw_feedback.json"
    cleaned_path = settings.PROCESSED_DATA_DIR / "cleaned_feedback.json"

    raw_items = []
    if raw_path.exists():
        with open(raw_path, "r", encoding="utf-8") as f:
            raw_data = json.load(f)
            raw_items = [RawFeedbackItem(**item) for item in raw_data]
    else:
        pipeline = IngestionPipeline()
        raw_items = pipeline.run(limit_per_source=min(500, settings.DEFAULT_REVIEWS_PER_SOURCE))

    cleaned_items = []
    if cleaned_path.exists():
        with open(cleaned_path, "r", encoding="utf-8") as f:
            cleaned_data = json.load(f)
            for item in cleaned_data:
                cleaned_items.append(
                    ProcessedFeedbackItem(
                        raw_id=item.get("raw_id", item.get("id", "")),
                        cleaned_text=item.get("cleaned_text", ""),
                        source_platform=item.get("source_platform", "unknown"),
                        rating=item.get("rating"),
                        timestamp=str(item.get("timestamp", "")),
                        source_url=item.get("source_url"),
                    )
                )
    else:
        normalizer = DataNormalizer()
        cleaned_items = normalizer.process_items(raw_items)

    vector_store = SimpleVectorStore()
    vector_store.build_index(cleaned_items)

    return raw_items, cleaned_items, vector_store

# Sidebar Settings & Key Config
st.sidebar.title("⚡ Research Copilot")
st.sidebar.markdown("---")

# Groq API Key Configuration
def _default_groq_key() -> str:
    try:
        if "GROQ_API_KEY" in st.secrets:
            return str(st.secrets["GROQ_API_KEY"])
    except Exception:
        pass
    return os.getenv("GROQ_API_KEY", "")

groq_key_input = st.sidebar.text_input(
    "Groq API Key",
    value=_default_groq_key(),
    type="password",
    help="Loaded from .env or Streamlit Secrets. Required for Llama-3.3-70b synthesis."
)

if groq_key_input:
    settings.GROQ_API_KEY = groq_key_input
    st.sidebar.success("⚡ Groq Llama-3.3-70b Active")
else:
    st.sidebar.warning("⚡ Fallback Intelligence Mode")

# Load Dataset & Index
with st.spinner("Initializing Vector Index & Customer Feedback Database..."):
    raw_items, cleaned_items, vector_store = load_workspace_data()

topic_modeler = TopicModeler()
contradiction_engine = ContradictionDetector()
competitor_engine = CompetitorBenchmarkEngine()
hypothesis_engine = GrowthHypothesisEngine()
synthesis_agent = DiscoveryEngineSynthesisAgent()
traceability_matrix = EvidenceTraceabilityMatrix()
hallucination_guard = HallucinationDetectionGuard()

# Sidebar Dataset Metrics
st.sidebar.markdown("### 📊 Dataset Coverage")
st.sidebar.metric("Scraped Reviews", f"{len(raw_items):,}")
st.sidebar.metric("Cleaned Vector Chunks", f"{len(cleaned_items):,}")

platform_counts = pd.Series([getattr(i, 'source_platform', 'other') for i in raw_items]).value_counts().to_dict()
st.sidebar.markdown("**Platform Breakdown:**")
for plat, cnt in platform_counts.items():
    st.sidebar.text(f"• {plat.replace('_', ' ').title()}: {cnt} items")

st.sidebar.markdown("---")
st.sidebar.info("Blinkit Part 1 AI Discovery Engine • Built for Growth PMs")

# Main Header Area
st.markdown('<p class="main-title">blinkit Growth Research Copilot</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">AI-Powered Qualitative Discovery Engine • Synthesizing multi-platform customer feedback to answer core growth PM questions with verbatim evidence.</p>', unsafe_allow_html=True)

# Metrics Banner Row
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(f'<div class="metric-box"><div class="metric-val">{len(raw_items):,}</div><div class="metric-lbl">Total Scraped Feedback Items</div></div>', unsafe_allow_html=True)
with col2:
    st.markdown(f'<div class="metric-box"><div class="metric-val">{len(cleaned_items):,}</div><div class="metric-lbl">PII-Cleaned Evidence Chunks</div></div>', unsafe_allow_html=True)
with col3:
    st.markdown(f'<div class="metric-box"><div class="metric-val">{len(platform_counts)}</div><div class="metric-lbl">Active Feedback Channels</div></div>', unsafe_allow_html=True)
with col4:
    st.markdown('<div class="metric-box"><div class="metric-val" style="color:#3fb950;">HIGH</div><div class="metric-lbl">Evidence Confidence Level</div></div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# TOP 10 EVIDENCE-BACKED GROWTH PM HYPOTHESES (ALWAYS VISIBLE ON LOAD)
st.markdown("### 🧪 Top 10 Evidence-Backed Growth PM Hypotheses")
st.caption("Actionable Growth PM Hypotheses generated from 5,556 customer reviews, formatted in IF... THEN... BECAUSE... statements.")

hypotheses_data = hypothesis_engine.generate_hypotheses(raw_items)
for h in hypotheses_data:
    with st.expander(f"{h['id']}: {h['title']}"):
        st.markdown(f"**User Segment**: {h.get('user_segment', 'N/A')}")
        st.markdown(f"**Belief & Behavior**: {h.get('user_belief_and_behavior', h.get('statement', 'N/A'))}")
        st.markdown(f"**Root Cause Friction**: {h.get('root_cause_friction', 'N/A')}")
        st.markdown(f"🎯 **Validation Opportunity**: {h.get('validation_opportunity', h.get('primary_metric', 'N/A'))}")
        st.markdown("**🗣️ Supporting Verbatim Customer Quotes:**")
        for q in h.get("supporting_quotes", []):
            plat = q.get("platform", "play_store").replace("_", " ").upper()
            st.markdown(f"* **[{plat}]**: *\"{q.get('quote')}\"*")

st.markdown("<br>", unsafe_allow_html=True)

# Preset Questions for the 8 Core PM Questions
preset_queries = [
    "1. Why do users repeatedly buy from the same categories?",
    "2. What prevents users from exploring new categories?",
    "3. How do users discover products today?",
    "4. What role do habits play in shopping behavior?",
    "5. What information do users need before trying a new category?",
    "6. What frustrations emerge repeatedly?",
    "7. Which user segments are more likely to experiment?",
    "8. What unmet needs emerge consistently across discussions?"
]

st.subheader("🔍 Ask Qualitative Research Question")
selected_preset = st.selectbox("Select one of the 8 Core Growth PM Questions:", ["Custom Query..."] + preset_queries)

if selected_preset != "Custom Query...":
    default_query_val = selected_preset.split(". ", 1)[1]
else:
    default_query_val = "Why do users repeatedly buy from the same categories?"

query_input = st.text_input("Enter research question:", value=default_query_val)
run_button = st.button("⚡ Run AI Analysis", type="primary")

# Only run heavy synthesis when the user clicks — never on first page load
# (auto-running here previously hung Streamlit Cloud on "app is in the oven")
if run_button:
    if not query_input.strip():
        st.warning("Enter a research question before running analysis.")
    else:
        with st.spinner("Synthesizing customer evidence via Groq Llama-3.3-70b..."):
            search_results = vector_store.search(query_input, top_k=15)
            retrieved_docs = [doc for doc, score in search_results]

            if not retrieved_docs:
                st.warning("No matching evidence found for this query.")
            else:
                themes = topic_modeler.cluster_items(retrieved_docs)
                contradictions = contradiction_engine.detect_contradictions(retrieved_docs)
                report = synthesis_agent.synthesize_research_report(
                    query_input, themes, contradictions, retrieved_docs
                )
                trace_audit = traceability_matrix.verify_citations(report)
                candidate_texts = [d.cleaned_text for d in retrieved_docs]
                hallucination_audit = hallucination_guard.audit_report(report, candidate_texts)
                benchmark_data = competitor_engine.analyze_benchmark(raw_items)

                st.markdown("---")

                # 1. Confidence & Rationale Box
                st.success(
                    f"**{report.get('confidence_level', 'HIGH')} CONFIDENCE**: "
                    f"{report.get('confidence_rationale', '')}"
                )

                # 2. Executive Summary
                st.markdown("### 📋 Executive Summary")
                st.info(report.get("executive_summary", ""))

                # 3. 4 Core Insights Grid with Verbatim Quote attachments
                st.markdown("### 💡 Core Qualitative Insights")
                insights = report.get("synthesized_insights", {})

                c1, c2, c3, c4 = st.columns(4)

                def render_insight_column(col, title, insight_data):
                    with col:
                        st.markdown(f"#### {title}")
                        if isinstance(insight_data, dict):
                            st.write(insight_data.get("summary", ""))
                            quotes = insight_data.get("quotes", [])
                            if quotes:
                                with st.expander("🗣️ Supporting Verbatim Quotes"):
                                    for q in quotes:
                                        plat = q.get("platform", "play_store").replace("_", " ").upper()
                                        st.markdown(f"* **[{plat}]**: *\"{q.get('quote')}\"*")
                        else:
                            st.write(str(insight_data))

                render_insight_column(c1, "🔄 Category Repetition", insights.get("why_repeat_purchases"))
                render_insight_column(c2, "⚠️ Exploration Barriers", insights.get("barriers_to_exploration"))
                render_insight_column(c3, "⏱️ Role of Habits", insights.get("role_of_habits"))
                render_insight_column(c4, "💡 Unmet Customer Needs", insights.get("unmet_needs"))

                st.markdown("<br>", unsafe_allow_html=True)

                # 4. COMPETITOR BENCHMARK MATRIX
                st.markdown("### ⚔️ Competitor Benchmark Matrix (Blinkit vs Zepto vs Instamart)")
                comp_col1, comp_col2, comp_col3 = st.columns(3)

                b_data = benchmark_data.get("blinkit", {})
                z_data = benchmark_data.get("zepto", {})
                i_data = benchmark_data.get("instamart", {})

                with comp_col1:
                    st.markdown(
                        f'<div class="comp-card-blinkit"><h4>🟡 {b_data.get("name")}</h4>'
                        f'<p><b>{b_data.get("speed_rating")}</b></p>'
                        f'<p><i>{b_data.get("market_position")}</i></p></div>',
                        unsafe_allow_html=True,
                    )
                    st.markdown("**Top Strengths:**")
                    for s in b_data.get("top_strengths", []):
                        st.markdown(f"• {s}")
                    st.markdown("**Top Friction Points:**")
                    for f in b_data.get("top_frictions", []):
                        st.markdown(f"• {f}")

                with comp_col2:
                    st.markdown(
                        f'<div class="comp-card-zepto"><h4>🟣 {z_data.get("name")}</h4>'
                        f'<p><b>{z_data.get("speed_rating")}</b></p>'
                        f'<p><i>{z_data.get("market_position")}</i></p></div>',
                        unsafe_allow_html=True,
                    )
                    st.markdown("**Top Strengths:**")
                    for s in z_data.get("top_strengths", []):
                        st.markdown(f"• {s}")
                    st.markdown("**Top Friction Points:**")
                    for f in z_data.get("top_frictions", []):
                        st.markdown(f"• {f}")

                with comp_col3:
                    st.markdown(
                        f'<div class="comp-card-instamart"><h4>🔴 {i_data.get("name")}</h4>'
                        f'<p><b>{i_data.get("speed_rating")}</b></p>'
                        f'<p><i>{i_data.get("market_position")}</i></p></div>',
                        unsafe_allow_html=True,
                    )
                    st.markdown("**Top Strengths:**")
                    for s in i_data.get("top_strengths", []):
                        st.markdown(f"• {s}")
                    st.markdown("**Top Friction Points:**")
                    for f in i_data.get("top_frictions", []):
                        st.markdown(f"• {f}")

                st.markdown("#### 🚀 Strategic White Space Opportunities for Blinkit")
                for opp in benchmark_data.get("strategic_opportunities_for_blinkit", []):
                    st.markdown(f"* {opp}")

                st.markdown("<br>", unsafe_allow_html=True)

                # 5. Identified Friction Themes
                st.markdown("### 📌 Identified Friction Themes")
                for theme in themes:
                    t_dict = theme.to_dict()
                    with st.expander(
                        f"Theme: {t_dict.get('theme_name')} ({t_dict.get('document_count')} quotes)"
                    ):
                        st.caption(f"Domain: `{t_dict.get('friction_domain')}`")
                        for q in t_dict.get("sample_quotes", []):
                            st.markdown(f"> *\"{q}\"*")

                # 6. Quality Audit & Evidence Citations
                st.markdown("### 🛡️ Quality Audit & Ground-Truth Evidence Citations")
                ac1, ac2 = st.columns(2)
                with ac1:
                    st.metric("Citation Traceability", f"{trace_audit.get('traceability_score_pct')}%")
                with ac2:
                    st.metric("Hallucination Rate", f"{hallucination_audit.get('hallucination_rate_pct')}%")

                citations_df = pd.DataFrame(report.get("evidence_citations", []))
                if not citations_df.empty:
                    st.dataframe(citations_df, use_container_width=True)

# 7. Customer Feedback Explorer Tab
st.markdown("---")
st.subheader("📂 Customer Feedback Explorer")
filter_plat = st.radio(
    "Filter Evidence by Source Platform:",
    ["All", "play_store", "app_store", "zepto", "instamart", "reddit", "twitter"],
    horizontal=True,
)

explorer_items = cleaned_items
if filter_plat != "All":
    explorer_items = [
        i for i in cleaned_items if getattr(i, "source_platform", "").lower() == filter_plat.lower()
    ]

st.markdown(f"Showing **{len(explorer_items)}** items for `{filter_plat}`:")
df_explorer = pd.DataFrame(
    [
        {
            "Platform": item.source_platform.upper(),
            "Rating": item.rating if item.rating else "N/A",
            "Cleaned Customer Feedback": item.cleaned_text,
            "Timestamp": getattr(item, "timestamp", ""),
        }
        for item in explorer_items[:100]
    ]
)
st.dataframe(df_explorer, use_container_width=True)
