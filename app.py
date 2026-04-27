import streamlit as st
from html import escape

from src.web_preprocessing import process_uploaded_data
from src.web_analysis import (
    run_full_analysis,
    plot_top_trigger_categories,
    plot_top_destination_categories,
    plot_top_bridge_categories,
    plot_top_transitions,
    plot_spending_distribution_pie,
    plot_transition_heatmap,
    plot_network_graph,
    plot_sankey,
)

st.set_page_config(
    page_title="Hidden Spending Paths",
    page_icon="💸",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    /* ---------- GLOBAL ---------- */
    :root {
        --bg-1: #0b1020;
        --bg-2: #121a31;
        --bg-3: #1a2240;
        --card: rgba(255, 255, 255, 0.08);
        --card-2: rgba(255, 255, 255, 0.06);
        --stroke: rgba(255, 255, 255, 0.14);
        --text: #edf2ff;
        --muted: #b8c3e0;
        --accent-1: #8b5cf6;
        --accent-2: #ec4899;
        --accent-3: #22c55e;
        --accent-4: #38bdf8;
        --accent-5: #f59e0b;
        --danger: #ef4444;
        --shadow: 0 18px 40px rgba(0, 0, 0, 0.28);
        --radius-xl: 24px;
        --radius-lg: 18px;
        --radius-md: 14px;
    }

    html, body, [class*="css"] {
        font-family: "Inter", "Segoe UI", sans-serif;
    }

    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stAppViewContainer"] > .main {
        background:
            radial-gradient(circle at top left, rgba(139, 92, 246, 0.22), transparent 28%),
            radial-gradient(circle at top right, rgba(236, 72, 153, 0.16), transparent 24%),
            linear-gradient(180deg, var(--bg-1) 0%, var(--bg-2) 48%, var(--bg-3) 100%) !important;
        color: var(--text) !important;
    }

    [data-testid="stHeader"] {
        background: rgba(0, 0, 0, 0) !important;
    }

    [data-testid="stToolbar"] {
        right: 1rem;
    }

    .block-container {
        padding-top: 1.6rem !important;
        padding-bottom: 2rem !important;
        max-width: 1450px;
    }

    /* ---------- SIDEBAR ---------- */
    section[data-testid="stSidebar"] {
        background:
            linear-gradient(180deg, rgba(17, 24, 39, 0.96) 0%, rgba(20, 29, 51, 0.94) 100%) !important;
        border-right: 1px solid rgba(255,255,255,0.08);
    }

    section[data-testid="stSidebar"] * {
        color: var(--text) !important;
    }

    .sidebar-brand {
        display: flex;
        align-items: center;
        gap: 0.9rem;
        padding: 1rem 1rem 1.05rem 1rem;
        border-radius: 18px;
        background: linear-gradient(135deg, rgba(139, 92, 246, 0.22), rgba(56, 189, 248, 0.12));
        border: 1px solid rgba(255,255,255,0.1);
        box-shadow: var(--shadow);
        margin-bottom: 1rem;
    }

    .brand-icon {
        width: 48px;
        height: 48px;
        border-radius: 14px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.2rem;
        background: linear-gradient(135deg, #8b5cf6, #ec4899);
        color: white;
        box-shadow: 0 10px 20px rgba(139, 92, 246, 0.35);
        flex-shrink: 0;
    }

    .brand-title {
        font-size: 1rem;
        font-weight: 800;
        color: #ffffff;
        line-height: 1.1;
    }

    .brand-subtitle {
        font-size: 0.84rem;
        color: var(--muted);
        margin-top: 0.18rem;
    }

    .side-section {
        margin-top: 1rem;
        margin-bottom: 0.35rem;
        font-size: 0.82rem;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #c9d4f5;
        font-weight: 800;
    }

    .side-note {
        margin-top: -0.25rem;
        margin-bottom: 0.7rem;
        color: var(--muted);
        font-size: 0.88rem;
        line-height: 1.45;
    }

    /* File uploader */
    div[data-testid="stFileUploader"] {
        background: rgba(255,255,255,0.06) !important;
        border: 1px dashed rgba(255,255,255,0.18) !important;
        border-radius: 18px !important;
        padding: 12px !important;
    }

    div[data-testid="stFileUploader"] > div,
    div[data-testid="stFileUploader"] section {
        background: transparent !important;
    }

    div[data-testid="stFileUploader"] button {
        background: linear-gradient(135deg, #8b5cf6, #ec4899) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
    }

    div[data-testid="stFileUploader"] button:hover {
        filter: brightness(1.05);
    }

    div[data-testid="stFileUploader"] small,
    div[data-testid="stFileUploader"] span {
        color: var(--muted) !important;
    }

    /* Inputs */
    .stCheckbox label,
    .stSlider label,
    .stSelectbox label {
        color: var(--text) !important;
        font-weight: 600 !important;
    }

    /* ---------- HERO ---------- */
    .hero-shell {
        position: relative;
        overflow: hidden;
        padding: 2.2rem 2rem 2rem 2rem;
        border-radius: 28px;
        margin-bottom: 1.4rem;
        background:
            radial-gradient(circle at top right, rgba(255,255,255,0.16), transparent 22%),
            linear-gradient(135deg, rgba(139, 92, 246, 0.95), rgba(30, 41, 59, 0.92) 55%, rgba(236, 72, 153, 0.88));
        border: 1px solid rgba(255,255,255,0.12);
        box-shadow: 0 24px 55px rgba(0, 0, 0, 0.32);
    }

    .hero-shell::after {
        content: "";
        position: absolute;
        top: -30px;
        right: -30px;
        width: 180px;
        height: 180px;
        border-radius: 50%;
        background: rgba(255,255,255,0.08);
        filter: blur(10px);
    }

    .hero-pill-wrap {
        display: flex;
        flex-wrap: wrap;
        gap: 0.55rem;
        margin-bottom: 1rem;
    }

    .hero-pill {
        background: rgba(255,255,255,0.12);
        border: 1px solid rgba(255,255,255,0.14);
        color: #f8fbff;
        border-radius: 999px;
        padding: 0.42rem 0.85rem;
        font-size: 0.82rem;
        font-weight: 700;
        backdrop-filter: blur(8px);
    }

    .hero-title {
        font-size: 3rem;
        font-weight: 900;
        line-height: 1.05;
        color: white;
        margin-bottom: 0.55rem;
        letter-spacing: -0.03em;
    }

    .hero-subtitle {
        font-size: 1.08rem;
        color: #eef2ff;
        max-width: 900px;
        line-height: 1.7;
        margin-bottom: 0.7rem;
    }

    .hero-footer {
        color: #dbe4ff;
        font-size: 0.92rem;
        font-weight: 600;
    }

    /* ---------- TABS ---------- */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.65rem;
        background: rgba(255,255,255,0.04);
        padding: 0.45rem;
        border-radius: 16px;
        border: 1px solid rgba(255,255,255,0.08);
        margin-bottom: 0.9rem;
    }

    .stTabs [data-baseweb="tab"] {
        height: 46px;
        border-radius: 12px;
        padding: 0 18px;
        background: transparent;
        color: #c9d4f5 !important;
        font-weight: 800 !important;
    }

    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, rgba(139,92,246,0.24), rgba(56,189,248,0.18)) !important;
        color: white !important;
        border-bottom: none !important;
    }

    /* ---------- SECTION HEADERS ---------- */
    .section-head {
        margin: 0.15rem 0 0.95rem 0;
    }

    .section-kicker {
        color: #9fb2e5;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        font-size: 0.76rem;
        font-weight: 800;
        margin-bottom: 0.25rem;
    }

    .section-title {
        color: #ffffff;
        font-size: 1.4rem;
        font-weight: 850;
        margin: 0;
    }

    .section-subtext {
        color: var(--muted);
        margin-top: 0.3rem;
        line-height: 1.6;
        font-size: 0.96rem;
    }

    /* ---------- METRICS ---------- */
    div[data-testid="stMetric"] {
        background:
            linear-gradient(180deg, rgba(255,255,255,0.09), rgba(255,255,255,0.05)) !important;
        border: 1px solid rgba(255,255,255,0.12) !important;
        border-radius: 20px !important;
        padding: 1.1rem 1rem !important;
        box-shadow: var(--shadow);
    }

    div[data-testid="stMetric"] label {
        color: #d9e3ff !important;
        font-weight: 700 !important;
        font-size: 0.9rem !important;
    }

    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: white !important;
        font-size: 2rem !important;
        font-weight: 900 !important;
    }

    /* ---------- CARDS / CHARTS ---------- */
    div[data-testid="stPlotlyChart"] {
        background: linear-gradient(180deg, rgba(255,255,255,0.08), rgba(255,255,255,0.05));
        border: 1px solid rgba(255,255,255,0.10);
        border-radius: 20px;
        padding: 0.6rem 0.6rem 0.2rem 0.6rem;
        box-shadow: var(--shadow);
        margin-bottom: 1rem;
    }

    div[data-testid="stDataFrame"] {
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 18px;
        padding: 0.5rem;
    }

    div[data-testid="stExpander"] {
        background: rgba(255,255,255,0.05) !important;
        border: 1px solid rgba(255,255,255,0.08) !important;
        border-radius: 18px !important;
        overflow: hidden;
    }

    details summary {
        font-weight: 700 !important;
    }

    /* ---------- INSIGHT CARDS ---------- */
    .insight-card {
        border-radius: 18px;
        padding: 1rem 1rem 1rem 1rem;
        border: 1px solid rgba(255,255,255,0.1);
        box-shadow: var(--shadow);
        min-height: 140px;
        margin-bottom: 0.85rem;
    }

    .insight-label {
        font-size: 0.8rem;
        font-weight: 800;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        margin-bottom: 0.55rem;
        opacity: 0.9;
    }

    .insight-text {
        font-size: 1rem;
        line-height: 1.7;
        font-weight: 650;
    }

    .insight-success {
        background: linear-gradient(135deg, rgba(34,197,94,0.18), rgba(15,118,110,0.14));
        color: #dcfce7;
    }

    .insight-info {
        background: linear-gradient(135deg, rgba(56,189,248,0.18), rgba(37,99,235,0.14));
        color: #dbeafe;
    }

    .insight-warning {
        background: linear-gradient(135deg, rgba(245,158,11,0.20), rgba(217,119,6,0.14));
        color: #fef3c7;
    }

    .insight-danger {
        background: linear-gradient(135deg, rgba(239,68,68,0.20), rgba(190,24,93,0.14));
        color: #fee2e2;
    }

    /* ---------- TEXT ---------- */
    h1, h2, h3, h4, h5, h6, p, span, label {
        color: inherit;
    }

    [data-testid="stMarkdownContainer"] p {
        color: var(--muted);
    }

    .mini-caption {
        color: #9fb2e5;
        font-size: 0.9rem;
        margin-bottom: 0.65rem;
        line-height: 1.6;
    }

    hr {
        border: none;
        border-top: 1px solid rgba(255,255,255,0.08);
        margin: 1.1rem 0 1rem 0;
    }

    /* ---------- ALERTS ---------- */
    div[data-testid="stWarning"],
    div[data-testid="stInfo"],
    div[data-testid="stSuccess"],
    div[data-testid="stError"] {
        border-radius: 16px !important;
        border: 1px solid rgba(255,255,255,0.08) !important;
    }

    /* ---------- SCROLLBAR ---------- */
    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }

    ::-webkit-scrollbar-thumb {
        background: rgba(255,255,255,0.18);
        border-radius: 999px;
    }

    ::-webkit-scrollbar-track {
        background: transparent;
    }

    /* ---------- FOOTER ---------- */
    footer {
        visibility: hidden;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero-shell">
        <div class="hero-pill-wrap">
            <span class="hero-pill">Interactive Dashboard</span>
            <span class="hero-pill">Graph Theory Insights</span>
            <span class="hero-pill">Spending Behavior Analysis</span>
        </div>
        <div class="hero-title">Hidden Spending Paths</div>
        <div class="hero-subtitle">
            Explore how money moves across categories, discover the strongest triggers and destinations,
            and visualize transitions through network-driven analytics.
        </div>
        <div class="hero-footer">
            Built for deep category analysis, transition discovery, and spending flow visualization.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Sidebar
st.sidebar.markdown(
    """
    <div class="sidebar-brand">
        <div class="brand-icon">✦</div>
        <div>
            <div class="brand-title">Dashboard Controls</div>
            <div class="brand-subtitle">Upload data and customize the analysis view</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.sidebar.markdown('<div class="side-section">Data Source</div>', unsafe_allow_html=True)
st.sidebar.markdown(
    '<div class="side-note">Upload your own CSV or analyze the default dataset already included in the project.</div>',
    unsafe_allow_html=True,
)
uploaded_file = st.sidebar.file_uploader("Upload CSV", type=["csv"])
use_default = st.sidebar.checkbox("Use default dataset", value=True)

st.sidebar.markdown('<div class="side-section">Category Analysis</div>', unsafe_allow_html=True)
top_n = st.sidebar.slider("Top categories", 5, 15, 10)
pie_n = st.sidebar.slider("Pie categories", 5, 12, 8)

st.sidebar.markdown('<div class="side-section">Network Graph</div>', unsafe_allow_html=True)
min_node = st.sidebar.slider("Min node strength", 0, 100, 10)
min_edge = st.sidebar.slider("Min edge weight", 0, 100, 5)

st.sidebar.markdown('<div class="side-section">Transitions</div>', unsafe_allow_html=True)
top_trans = st.sidebar.slider("Top transitions", 5, 20, 10)

st.sidebar.markdown('<div class="side-section">Sankey</div>', unsafe_allow_html=True)
top_sankey = st.sidebar.slider("Top flows", 3, 10, 6)

# Data
file = uploaded_file if uploaded_file else "data/budget_data.csv" if use_default else None

if not file:
    st.warning("Upload file or enable default dataset")
    st.stop()

data = process_uploaded_data(file)
analysis = run_full_analysis(data["cleaned_df"], data["edge_df"], data["graph"])

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["Overview", "Category", "Transitions", "Graph"])

with tab1:
    st.markdown(
        """
        <div class="section-head">
            <div class="section-kicker">Dashboard Summary</div>
            <div class="section-title">Overview Snapshot</div>
            <div class="section-subtext">
                Review the dataset size, graph structure, and the strongest narrative signals extracted from the spending behavior model.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Transactions", data["summary"]["total_transactions"])
    c2.metric("Categories", data["summary"]["total_categories"])
    c3.metric("Nodes", data["summary"]["total_nodes"])
    c4.metric("Edges", data["summary"]["total_edges"])

    st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
    st.markdown(
        """
        <div class="section-head">
            <div class="section-kicker">Model Findings</div>
            <div class="section-title">Key Insights</div>
            <div class="section-subtext">
                These highlights summarize the most influential behavior patterns detected across categories and transitions.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    i1, i2 = st.columns(2)
    with i1:
        st.markdown(
            f"""
            <div class="insight-card insight-success">
                <div class="insight-label">Top Trigger Category</div>
                <div class="insight-text">{escape(str(analysis["insights"]["top_trigger"]))}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            f"""
            <div class="insight-card insight-warning">
                <div class="insight-label">Top Bridge Category</div>
                <div class="insight-text">{escape(str(analysis["insights"]["top_bridge"]))}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with i2:
        st.markdown(
            f"""
            <div class="insight-card insight-info">
                <div class="insight-label">Top Destination Category</div>
                <div class="insight-text">{escape(str(analysis["insights"]["top_destination"]))}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            f"""
            <div class="insight-card insight-danger">
                <div class="insight-label">Top Transition Pattern</div>
                <div class="insight-text">{escape(str(analysis["insights"]["top_transition"]))}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        """
        <div class="section-head" style="margin-top: 0.7rem;">
            <div class="section-kicker">Data Inspection</div>
            <div class="section-title">Data Preview</div>
            <div class="section-subtext">
                Expand the sections below to inspect the cleaned transactional data and generated edge list.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    d1, d2 = st.columns(2)

    with d1:
        with st.expander("Cleaned Data", expanded=False):
            st.dataframe(data["cleaned_df"].head(20), width="stretch")

    with d2:
        with st.expander("Edge List", expanded=False):
            st.dataframe(data["edge_df"].head(20), width="stretch")

with tab2:
    st.markdown(
        """
        <div class="section-head">
            <div class="section-kicker">Category Intelligence</div>
            <div class="section-title">Category Analysis</div>
            <div class="section-subtext">
                Compare top trigger, destination, and bridge categories, then review the overall spending distribution breakdown.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("#### Top Trigger Categories")
    st.plotly_chart(
        plot_top_trigger_categories(analysis["out_strength_df"], top_n),
        width="stretch"
    )

    st.markdown("#### Top Destination Categories")
    st.plotly_chart(
        plot_top_destination_categories(analysis["in_strength_df"], top_n),
        width="stretch"
    )

    st.markdown("#### Top Bridge Categories")
    st.plotly_chart(
        plot_top_bridge_categories(analysis["betweenness_df"], top_n),
        width="stretch"
    )

    st.markdown("#### Spending Distribution")
    st.plotly_chart(
        plot_spending_distribution_pie(analysis["distribution_df"], pie_n),
        width="stretch"
    )

with tab3:
    st.markdown(
        """
        <div class="section-head">
            <div class="section-kicker">Flow Patterns</div>
            <div class="section-title">Transition Analysis</div>
            <div class="section-subtext">
                Review the strongest category-to-category transitions and inspect the broader relationship intensity through the heatmap.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("#### Top Category Transitions")
    st.plotly_chart(
        plot_top_transitions(analysis["top_transitions_df"].head(top_trans)),
        width="stretch"
    )

    st.markdown("#### Transition Matrix Heatmap")
    st.plotly_chart(
        plot_transition_heatmap(data["edge_df"]),
        width="stretch"
    )

with tab4:
    st.markdown(
        """
        <div class="section-head">
            <div class="section-kicker">Network View</div>
            <div class="section-title">Graph Exploration</div>
            <div class="section-subtext">
                Visualize the spending behavior network and trace dominant flow paths using the Sankey representation.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("#### Spending Behavior Network Graph")
    st.plotly_chart(
        plot_network_graph(data["graph"], min_node, min_edge),
        width="stretch"
    )

    st.markdown("#### Spending Flow (Sankey Diagram)")
    st.plotly_chart(
        plot_sankey(analysis["top_transitions_df"], top_sankey),
        width="stretch"
    )