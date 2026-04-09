<<<<<<< HEAD
"""
ui/app.py
Streamlit Frontend with extremely custom dark mode CSS.
"""
import streamlit as st
import requests
import json
import os
import plotly.express as px
import pandas as pd
from dotenv import load_dotenv

load_dotenv()
st.set_page_config(page_title="Aletheia Dashboard", layout="wide", initial_sidebar_state="expanded")

# --- Custom CSS Injection based on mockup ---
# Mockup colors: BG #020205, Cards #0f1117, Card Border #2d3148
# Accents cyan #06b6d4, violet #8b5cf6, amber #f59e0b
st.markdown("""
<style>
/* CSS Reset and root overrides */
:root {
    --bg: #020205;
    --card: #0f1117;
    --border: #2d3148;
    --accent: #6366f1;
    --text-main: #f8fafc;
    --text-muted: #94a3b8;
    --cyan: #06b6d4;
    --violet: #8b5cf6;
    --amber: #f59e0b;
}

[data-testid="stAppViewContainer"] {
    background-color: var(--bg);
    color: var(--text-main);
}
[data-testid="stHeader"] {
    background-color: transparent !important;
}
[data-testid="stSidebar"] {
    background-color: #06060c !important;
    border-right: 1px solid var(--border);
}

/* Metric Cards Custom */
.metric-card-container {
    display: flex;
    gap: 15px;
    margin-bottom: 30px;
}
.metric-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 16px;
    flex: 1;
    position: relative;
}
.metric-card.border-cyan { border-top: 3px solid var(--cyan); }
.metric-card.border-violet { border-top: 3px solid var(--violet); }
.metric-card.border-amber { border-top: 3px solid var(--amber); }

/* Paper Cards Custom */
.paper-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 20px;
    margin-bottom: 20px;
}
.paper-title {
    font-size: 1.1rem;
    font-weight: 700;
    color: var(--text-main);
    margin-bottom: 5px;
}
.paper-meta {
    font-size: 0.85rem;
    color: var(--text-muted);
    margin-bottom: 12px;
}
.paper-abstract {
    font-size: 0.95rem;
    line-height: 1.5;
    color: var(--text-muted);
}
.badge-link {
    display: inline-flex;
    align-items: center;
    padding: 4px 10px;
    border-radius: 20px;
    font-size: 0.8rem;
    font-weight: 600;
    text-decoration: none;
    margin-right: 8px;
    border: 1px solid;
    transition: all 0.2s;
}
.badge-youtube { color: #f87171; border-color: #f87171; background: rgba(248,113,113,0.1); }
.badge-article { color: #60a5fa; border-color: #60a5fa; background: rgba(96,165,250,0.1); }
.badge-paper { color: #34d399; border-color: #34d399; background: rgba(52,211,153,0.1); }
.badge-link:hover { opacity: 0.8; }
</style>
""", unsafe_allow_html=True)

API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000")
# Using a local mock token since Streamlit -> FastAPI for auth is bypassed for this demo
HEADERS = {"Authorization": "Bearer local_dev_token"}

def page_research():
    st.title("Research dashboard")
    st.markdown("<div style='color:#94a3b8; margin-top:-15px; margin-bottom: 20px;'>Explore the latest in AI research</div>", unsafe_allow_html=True)
    
    # Custom Sidebar Params
    st.sidebar.markdown("### Parameters")
    q = st.sidebar.text_input("Search research...", "Scaling laws in LLMs")
    min_yr = st.sidebar.slider("Min Year", 2010, 2025, 2020)
    max_res = st.sidebar.slider("Max Results", 5, 50, 10)
    threshold = st.sidebar.slider("Relevance threshold", 5, 20, 12)
    
    if st.sidebar.button("Run Aletheia ☄️", use_container_width=True, type="primary"):
        with st.spinner("Initializing Multi-Agent Intelligence..."):
            try:
                res = requests.post(f"{API_BASE}/research/run", json={
                    "query": q,
                    "min_year": min_yr,
                    "max_results": max_res,
                    "relevance_threshold": threshold
                }, headers=HEADERS)
                res.raise_for_status()
                data = res.json()
                st.session_state["recent_run"] = data
            except Exception as e:
                st.error(f"Execution Error: {e}")

    if "recent_run" in st.session_state:
        data = st.session_state["recent_run"]
        if "error" in data:
            st.error(data["error"])
            return

        syn = data.get("synthesis", {})
        papers = data.get("scored_papers", [])
        resources = data.get("resources", {})
        
        # Metrics Top Row
        st.markdown(f"""
        <div class="metric-card-container">
            <div class="metric-card border-cyan">
                <div style="font-size:0.8rem; color:#94a3b8;">Papers Processed</div>
                <div style="font-size:2rem; font-weight:700;">{len(papers)}</div>
            </div>
            <div class="metric-card border-violet">
                <div style="font-size:0.8rem; color:#94a3b8;">Schema Validity</div>
                <div style="font-size:2rem; font-weight:700;">{data.get("eval_report",{}).get("schema_ok_pct", 0):.0f}%</div>
            </div>
            <div class="metric-card border-amber">
                <div style="font-size:0.8rem; color:#94a3b8;">Resources Fetched</div>
                <div style="font-size:2rem; font-weight:700;">{sum(len(v) for v in resources.values())}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        tab1, tab2, tab3 = st.tabs(["Discover", "Papers", "Analytics"])
        
        with tab1:
            st.markdown("### Executive Summary")
            st.info(syn.get("executive_summary", "No summary available."))
            
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("#### Consensus")
                for item in syn.get("consensus_findings", []):
                    st.markdown(f"- {item}")
            with c2:
                st.markdown("#### Research Gaps")
                for item in syn.get("research_gaps", []):
                    st.markdown(f"- {item}")

        with tab2:
            st.markdown("### Top Analyzed Papers")
            for p in papers:
                title = p.get("title", "")
                auth_str = f"Year: {p.get('year', 'N/A')} • Score: {p.get('relevance_score', 0)}"
                extract = p.get("extraction_json", {})
                abs_str = " ".join(extract.get("key_findings", [])) if extract.get("key_findings") else p.get("abstract", "No abstract available.")[:300]
                
                # Links HTML
                links_html = ""
                for link in resources.get(title, []):
                    t = link.get('type','article')
                    css_class = ""
                    icon = ""
                    if t == 'video':
                        css_class = "badge-youtube"
                        icon = "🎥"
                    elif t == 'article':
                        css_class = "badge-article"
                        icon = "📄"
                    else:
                        css_class = "badge-paper"
                        icon = "📑"
                    links_html += f"<a href='{link['url']}' target='_blank' class='badge-link {css_class}'>{icon} {link.get('title','Link')}</a>"
                
                st.markdown(f"""
                <div class="paper-card">
                    <div class="paper-title">{title}</div>
                    <div class="paper-meta">{auth_str}</div>
                    <div class="paper-abstract">{abs_str}</div>
                    <div style="margin-top:15px;">{links_html}</div>
                </div>
                """, unsafe_allow_html=True)

        with tab3:
            if papers:
                df = pd.DataFrame(papers)
                st.write("Score Distribution")
                if "relevance_score" in df.columns:
                    fig = px.histogram(df, x="relevance_score", template="plotly_dark", color_discrete_sequence=['#6366f1'])
                    st.plotly_chart(fig, use_container_width=True)

def page_pdf():
    st.title("PDF Research & RAG")
    uploaded = st.file_uploader("Upload Paper PDF", type=["pdf"])
    if uploaded:
        if st.button("Process PDF"):
            with st.spinner("Chunking & Embedding..."):
                try:
                    res = requests.post(f"{API_BASE}/pdf/upload", files={"file": (uploaded.name, uploaded.getvalue(), "application/pdf")}, headers=HEADERS)
                    st.session_state["pdf_doc_id"] = res.json().get("document_id")
                    st.success("PDF Ready for Querying!")
                except Exception as e:
                    st.error(f"Upload failed: {e}")

    if "pdf_doc_id" in st.session_state:
        st.markdown("---")
        st.markdown("### Chat with Paper")
        q = st.chat_input("Ask a question...")
        if q:
            with st.chat_message("user"):
                st.write(q)
            res = requests.post(f"{API_BASE}/pdf/query", json={"document_id": st.session_state["pdf_doc_id"], "question": q}, headers=HEADERS)
            data = res.json()
            with st.chat_message("assistant"):
                st.write(data.get("answer", "Error retrieving answer."))
                with st.expander("Sources"):
                    for s in data.get("sources", []):
                        st.markdown(f"**Pg {s['page']}**: {s['chunk_text']}")

# Main Nav
pages = {
    "Discover (Graph)": page_research,
    "PDF Research": page_pdf
}
st.sidebar.markdown("### 🌟 Navigation")
sel = st.sidebar.radio("", list(pages.keys()))
pages[sel]()
=======
import streamlit as st
import asyncio
import json
import pandas as pd
from dotenv import load_dotenv

import sys
import os
# Insert at 0 so local modules take precedence over any installed packages with the same name
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from graph.research_graph import build_graph
from db.storage import get_runs, get_papers_by_run
from rag.vectorstore import retrieve_context

load_dotenv()

st.set_page_config(page_title="AI Research Agent", layout="wide", page_icon="🔬")

# ----- CSS for styling Badges and modern look -----
st.markdown("""
<style>
    /* Dark theme overrides */
    .stApp { background-color: #0f1117; }
    
    /* Hide default Streamlit branding */
    #MainMenu, footer, header { visibility: hidden; }
    
    /* Custom metric cards / expanders */
    [data-testid="metric-container"], .streamlit-expanderHeader {
        background: #1e2130;
        border: 1px solid #2d3148;
        border-radius: 12px;
        padding: 16px;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: #13151f;
        border-right: 1px solid #2d3148;
    }
    
    /* Button styling */
    .stButton > button {
        background: #6366f1;
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        width: 100%;
        transition: all 0.2s ease-in-out;
    }
    .stButton > button:hover {
        background: #4f46e5;
        border: none;
        color: white;
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        color: #94a3b8;
        border-bottom: 2px solid transparent;
    }
    .stTabs [aria-selected="true"] {
        color: #6366f1;
        border-bottom: 2px solid #6366f1;
    }

    /* Badges */
    .badge {
        display: inline-block;
        padding: 0.25em 0.6em;
        font-size: 0.85em;
        font-weight: 700;
        line-height: 1;
        text-align: center;
        white-space: nowrap;
        vertical-align: baseline;
        border-radius: 0.5rem;
        color: white;
    }
    .bg-blue { background-color: #0d6efd; }
    .bg-green { background-color: #198754; }
    .bg-orange { background-color: #fd7e14; }
    .bg-gray { background-color: #6c757d; }
</style>
""", unsafe_allow_html=True)

def source_badge(source: str) -> str:
    src = str(source).lower()
    if "semantic scholar" in src:
        return f'<span class="badge bg-blue">{source}</span>'
    elif "openalex" in src:
        return f'<span class="badge bg-green">{source}</span>'
    elif "arxiv" in src:
        return f'<span class="badge bg-orange">{source}</span>'
    else:
        return f'<span class="badge bg-gray">{source}</span>'

# ----- SIDEBAR -----
st.sidebar.title("🔬 AI Research Agent")
st.sidebar.markdown("Configure and run the multi-agent literature review pipeline.")

query = st.sidebar.text_area("Research Topic / Query", "What are the latest advancements in Multi-Agent RL?")
min_year = st.sidebar.slider("Minimum Year", 2000, 2026, 2022)
max_results = st.sidebar.slider("Max Results Per Source", 1, 25, 5)
relevance_res = st.sidebar.slider("Relevance Threshold", 0.0, 30.0, 10.0, 1.0)

run_button = st.sidebar.button("Run Research Pipeline", type="primary")

# ----- MAIN UI TABS -----
tab_summary, tab_papers, tab_semantic, tab_history = st.tabs([
    "📝 Summary", "📚 Papers", "🔍 Semantic Search", "🕰️ History"
])

async def run_pipeline():
    graph = build_graph()
    initial_state = {
        "query": query,
        "config": {
            "max_results_per_source": max_results,
            "min_year": min_year,
            "relevance_threshold": relevance_res
        },
        "retry_count": 0
    }
    
    with st.status("Executing Research Pipeline...", expanded=True) as status:
        try:
            # We will manually iterate async stream to update UI
            status.update(label="Collecting papers from asyncio APIs...", state="running")
            state = initial_state
            
            async for step in graph.astream(initial_state):
                for node_name, node_state in step.items():
                    status.update(label=f"Processed step: {node_name}", state="running")
                    if isinstance(node_state, dict):
                        state.update(node_state)
                    
            status.update(label="Pipeline finished successfully!", state="complete")
            return state
        except Exception as e:
            import traceback
            tb = traceback.format_exc()
            status.update(label=f"Pipeline failed: {e}\n\nTraceback:\n{tb}", state="error")
            return state

if run_button:
    if not query.strip():
        st.sidebar.error("Query cannot be empty.")
    else:
        # Run pipeline asynchronously using asyncio loop handling
        st.session_state["pipeline_result"] = asyncio.run(run_pipeline())

# ----- SHARED DATA -----
result = st.session_state.get("pipeline_result", {})
if result is None:
    result = {}
synthesis = result.get("synthesis", {})
scored_papers = result.get("scored_papers", [])

# ----- TAB: SUMMARY -----
with tab_summary:
    if synthesis:
        st.header("Executive Summary")
        st.write(synthesis.get("executive_summary", "No summary available."))
        
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Research Gaps")
            for gap in synthesis.get("research_gaps", []):
                st.markdown(f"- {gap}")
                
            st.subheader("Consensus Findings")
            for conf in synthesis.get("consensus_findings", []):
                st.markdown(f"- {conf}")
                
        with col2:
            st.subheader("Future Directions")
            for fd in synthesis.get("future_directions", []):
                st.markdown(f"- {fd}")
                
            st.subheader("Conflicting Findings")
            for conf in synthesis.get("conflicting_findings", []):
                st.markdown(f"- {conf}")
                
        st.subheader("Top Papers")
        for p in synthesis.get("top_papers", []):
            st.markdown(f"**{p.get('title')}**")
            st.caption(f"Rationale: {p.get('rationale')}")
    else:
        st.info("Run the pipeline or select a historical run to view the summary.")

# ----- TAB: PAPERS -----
with tab_papers:
    if scored_papers:
        # Filter mostly valid ones
        df_papers = []
        for p in scored_papers:
            df_papers.append({
                "Title": p.get("title"),
                "Year": p.get("year"),
                "Source": p.get("source"),
                "Score": p.get("score"),
                "Valid": p.get("extraction_valid", False),
                "Key Findings": p.get("extracted_data", {}).get("key_findings", []),
                "relevance_tags": p.get("extracted_data", {}).get("relevance_tags", [])
            })
            
        st.subheader(f"Extracted Papers ({len(df_papers)})")
        
        for p in df_papers:
            with st.expander(f"{p['Title']} ({p['Year']}) - Score: {p['Score']}"):
                st.markdown(source_badge(p['Source']), unsafe_allow_html=True)
                if p["relevance_tags"]:
                    tags = ", ".join(p["relevance_tags"])
                    st.caption(f"Tags: {tags}")
                st.write("**Key Findings:**")
                for kf in p["Key Findings"]:
                    st.markdown(f"- {kf}")
                st.write(f"Valid Extraction: {p['Valid']}")
    else:
        st.info("No papers to display.")

# ----- TAB: SEMANTIC SEARCH -----
with tab_semantic:
    st.subheader("Semantic Search over ChromaDB")
    st.write("Query the local vector store for specific insights from downloaded abstracts.")
    
    search_q = st.text_input("Enter your specific question:")
    if st.button("Search Fragments"):
        if search_q.strip():
            chunks = retrieve_context(search_q, top_k=5)
            if not chunks:
                st.warning("No relevant chunks found.")
            else:
                for i, c in enumerate(chunks):
                    with st.container():
                        meta = c["metadata"]
                        st.markdown(f"**{i+1}. {meta.get('title')} ({meta.get('year')})** | Distance: `{c.get('distance', 'N/A')}`")
                        st.markdown(source_badge(meta.get("source", "Unknown")), unsafe_allow_html=True)
                        st.write(f"> {c['document']}")
                        st.divider()

# ----- TAB: HISTORY -----
with tab_history:
    st.subheader("Past Research Runs")
    runs = get_runs()
    if not runs:
        st.info("No historical runs found.")
    else:
        for r in runs:
            with st.expander(f"[{r['run_date'][:10]}] Query: {r['query']}"):
                st.write(f"**Papers Cached:** {r['paper_count']}")
                st.write(f"**Top Finding:** {r['top_finding']}")
                
                if st.button("Load this run", key=f"load_{r['id']}"):
                    st.session_state["pipeline_result"] = {
                        "synthesis": json.loads(r["synthesis_json"]) if r["synthesis_json"] else {},
                        "scored_papers": get_papers_by_run(r["id"])
                    }
                    st.success("Loaded! Check the Summary and Papers tabs.")
>>>>>>> 0fb448ea (Research Agent)
