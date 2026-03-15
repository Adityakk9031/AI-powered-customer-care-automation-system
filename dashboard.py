"""
Beastlife AI Customer Support - Interactive Dashboard
Run with: streamlit run dashboard.py
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
from datetime import datetime

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Beastlife AI Support Dashboard",
    page_icon="🦁",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    /* Global */
    .stApp {
        font-family: 'Inter', sans-serif;
    }

    /* Header */
    .main-header {
        background: linear-gradient(135deg, #0f0f0f 0%, #1a1a2e 50%, #16213e 100%);
        padding: 2rem 2.5rem;
        border-radius: 16px;
        margin-bottom: 1.5rem;
        border: 1px solid rgba(255,255,255,0.05);
    }
    .main-header h1 {
        color: #ffffff;
        font-size: 2rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .main-header p {
        color: #a0aec0;
        font-size: 1rem;
        margin: 0.3rem 0 0 0;
    }
    .brand-accent {
        background: linear-gradient(90deg, #f59e0b, #ef4444);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
    }

    /* Metric cards */
    .metric-card {
        background: linear-gradient(135deg, #1e1e2f 0%, #2d2d44 100%);
        padding: 1.5rem;
        border-radius: 14px;
        border: 1px solid rgba(255,255,255,0.06);
        text-align: center;
        transition: transform 0.2s ease;
    }
    .metric-card:hover {
        transform: translateY(-2px);
    }
    .metric-value {
        font-size: 2.4rem;
        font-weight: 800;
        color: #f59e0b;
        margin: 0;
    }
    .metric-label {
        font-size: 0.85rem;
        color: #94a3b8;
        margin: 0.3rem 0 0 0;
        text-transform: uppercase;
        letter-spacing: 1px;
        font-weight: 600;
    }

    /* Section headers */
    .section-header {
        font-size: 1.3rem;
        font-weight: 700;
        color: #e2e8f0;
        margin: 1.5rem 0 0.8rem 0;
        padding-bottom: 0.4rem;
        border-bottom: 2px solid #f59e0b;
        display: inline-block;
    }

    /* Automation card */
    .auto-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #1e293b 100%);
        padding: 1.2rem 1.5rem;
        border-radius: 12px;
        border-left: 4px solid #f59e0b;
        margin-bottom: 0.8rem;
    }
    .auto-card h4 {
        color: #f59e0b;
        margin: 0 0 0.4rem 0;
        font-size: 1rem;
        font-weight: 700;
    }
    .auto-card p {
        color: #cbd5e1;
        margin: 0;
        font-size: 0.9rem;
        line-height: 1.5;
    }

    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    div[data-testid="stMetric"] {
        background: linear-gradient(135deg, #1e1e2f 0%, #2d2d44 100%);
        padding: 1rem;
        border-radius: 12px;
        border: 1px solid rgba(255,255,255,0.06);
    }
</style>
""", unsafe_allow_html=True)


# ── Data Loading ──────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    """Load classified data, or fall back to running classification."""
    if os.path.exists("classified_queries.csv"):
        df = pd.read_csv("classified_queries.csv")
    elif os.path.exists("dataset.csv"):
        st.warning("⚠️ No classified data found. Running classification...")
        from classify import classify_dataset
        df = classify_dataset("dataset.csv", "classified_queries.csv")
    else:
        st.error("❌ No dataset found. Please add dataset.csv to the project.")
        st.stop()

    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df["week"] = df["timestamp"].dt.isocalendar().week.astype(int)
    df["week_label"] = df["timestamp"].dt.to_period("W").apply(
        lambda x: x.start_time.strftime("%b %d")
    )
    return df


df = load_data()

# ── Color palette ─────────────────────────────────────────────────────────────
COLORS = {
    "order_status": "#f59e0b",
    "delivery_delay": "#ef4444",
    "refund_request": "#8b5cf6",
    "product_issue": "#ec4899",
    "subscription_issue": "#06b6d4",
    "payment_failure": "#f97316",
    "general_question": "#10b981",
    "other": "#64748b",
}

CATEGORY_EMOJI = {
    "order_status": "📦",
    "delivery_delay": "🚚",
    "refund_request": "💰",
    "product_issue": "🔧",
    "subscription_issue": "🔄",
    "payment_failure": "💳",
    "general_question": "❓",
    "other": "📝",
}

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>🦁 <span class="brand-accent">BEASTLIFE</span> AI Support Dashboard</h1>
    <p>AI-powered customer query analysis &amp; automation insights</p>
</div>
""", unsafe_allow_html=True)


# ── Sidebar Filters ───────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🔍 Filters")
    selected_categories = st.multiselect(
        "Categories",
        options=sorted(df["category"].unique()),
        default=sorted(df["category"].unique()),
    )
    selected_channels = st.multiselect(
        "Channels",
        options=sorted(df["channel"].unique()),
        default=sorted(df["channel"].unique()),
    )
    st.markdown("---")
    st.markdown("### ℹ️ About")
    st.markdown(
        "This dashboard uses **Gemini 2.5 Flash** to classify "
        "customer support queries and surface actionable insights."
    )

# Apply filters
mask = df["category"].isin(selected_categories) & df["channel"].isin(selected_channels)
filtered = df[mask]

if filtered.empty:
    st.warning("No data matches your filters. Please adjust the sidebar filters.")
    st.stop()


# ── KPI Metrics ───────────────────────────────────────────────────────────────
total_queries = len(filtered)
num_categories = filtered["category"].nunique()
avg_confidence = filtered["confidence"].mean() * 100
top_issue = filtered["category"].value_counts().idxmax()
top_issue_pct = (filtered["category"].value_counts().max() / total_queries) * 100

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(f"""
    <div class="metric-card">
        <p class="metric-value">{total_queries}</p>
        <p class="metric-label">Total Queries</p>
    </div>
    """, unsafe_allow_html=True)
with col2:
    st.markdown(f"""
    <div class="metric-card">
        <p class="metric-value">{num_categories}</p>
        <p class="metric-label">Categories</p>
    </div>
    """, unsafe_allow_html=True)
with col3:
    st.markdown(f"""
    <div class="metric-card">
        <p class="metric-value">{avg_confidence:.0f}%</p>
        <p class="metric-label">Avg Confidence</p>
    </div>
    """, unsafe_allow_html=True)
with col4:
    emoji = CATEGORY_EMOJI.get(top_issue, "📊")
    st.markdown(f"""
    <div class="metric-card">
        <p class="metric-value" style="font-size:1.4rem;">{emoji} {top_issue_pct:.0f}%</p>
        <p class="metric-label">Top Issue</p>
    </div>
    """, unsafe_allow_html=True)


st.markdown("<br>", unsafe_allow_html=True)


# ── Category Distribution (Donut + Bar) ──────────────────────────────────────
st.markdown('<p class="section-header">📊 Category Distribution</p>', unsafe_allow_html=True)

cat_counts = filtered["category"].value_counts().reset_index()
cat_counts.columns = ["category", "count"]
cat_counts["percentage"] = (cat_counts["count"] / total_queries * 100).round(1)
cat_counts["color"] = cat_counts["category"].map(COLORS)

col_left, col_right = st.columns(2)

with col_left:
    fig_donut = go.Figure(data=[go.Pie(
        labels=cat_counts["category"],
        values=cat_counts["count"],
        hole=0.55,
        marker=dict(colors=cat_counts["color"].tolist()),
        textinfo="percent+label",
        textfont=dict(size=12, color="white"),
        hovertemplate="<b>%{label}</b><br>Count: %{value}<br>Percentage: %{percent}<extra></extra>",
    )])
    fig_donut.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="white", family="Inter"),
        showlegend=False,
        margin=dict(t=20, b=20, l=20, r=20),
        height=380,
        annotations=[dict(
            text=f"<b>{total_queries}</b><br>queries",
            x=0.5, y=0.5, font=dict(size=18, color="white"),
            showarrow=False,
        )],
    )
    st.plotly_chart(fig_donut, use_container_width=True)

with col_right:
    fig_bar = px.bar(
        cat_counts.sort_values("count", ascending=True),
        x="count",
        y="category",
        orientation="h",
        color="category",
        color_discrete_map=COLORS,
        text=cat_counts.sort_values("count", ascending=True).apply(
            lambda r: f"{r['count']}  ({r['percentage']}%)", axis=1
        ),
    )
    fig_bar.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="white", family="Inter"),
        showlegend=False,
        xaxis=dict(showgrid=False, showticklabels=False, title=""),
        yaxis=dict(title="", tickfont=dict(size=12)),
        margin=dict(t=20, b=20, l=10, r=20),
        height=380,
    )
    fig_bar.update_traces(textposition="outside", textfont=dict(size=12, color="white"))
    st.plotly_chart(fig_bar, use_container_width=True)


# ── Issue Distribution Table ──────────────────────────────────────────────────
st.markdown('<p class="section-header">📋 Issue Distribution Table</p>', unsafe_allow_html=True)

table_data = cat_counts.copy()
table_data["emoji"] = table_data["category"].map(CATEGORY_EMOJI)
table_data["Issue Type"] = table_data["emoji"] + " " + table_data["category"].str.replace("_", " ").str.title()
table_data["Queries"] = table_data["count"]
table_data["% of Total"] = table_data["percentage"].apply(lambda x: f"{x}%")
st.dataframe(
    table_data[["Issue Type", "Queries", "% of Total"]].reset_index(drop=True),
    use_container_width=True,
    hide_index=True,
)


# ── Trends Over Time ─────────────────────────────────────────────────────────
st.markdown('<p class="section-header">📈 Trends Over Time (Weekly)</p>', unsafe_allow_html=True)

weekly = filtered.groupby(["week_label", "category"]).size().reset_index(name="count")

fig_trend = px.line(
    weekly,
    x="week_label",
    y="count",
    color="category",
    color_discrete_map=COLORS,
    markers=True,
)
fig_trend.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="white", family="Inter"),
    xaxis=dict(title="Week Starting", gridcolor="rgba(255,255,255,0.05)"),
    yaxis=dict(title="Query Count", gridcolor="rgba(255,255,255,0.05)"),
    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="center",
        x=0.5,
        font=dict(size=11),
    ),
    margin=dict(t=50, b=30),
    height=400,
)
fig_trend.update_traces(line=dict(width=2.5))
st.plotly_chart(fig_trend, use_container_width=True)


# ── Channel Breakdown ────────────────────────────────────────────────────────
st.markdown('<p class="section-header">📱 Queries by Channel</p>', unsafe_allow_html=True)

channel_colors = {
    "instagram": "#E1306C",
    "whatsapp": "#25D366",
    "email": "#4A90D9",
    "website_chat": "#9b59b6",
}

ch_counts = filtered["channel"].value_counts().reset_index()
ch_counts.columns = ["channel", "count"]

fig_channel = px.bar(
    ch_counts,
    x="channel",
    y="count",
    color="channel",
    color_discrete_map=channel_colors,
    text="count",
)
fig_channel.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="white", family="Inter"),
    showlegend=False,
    xaxis=dict(title="", tickfont=dict(size=13)),
    yaxis=dict(title="Count", gridcolor="rgba(255,255,255,0.05)"),
    margin=dict(t=20, b=30),
    height=320,
)
fig_channel.update_traces(textposition="outside", textfont=dict(size=14, color="white"))
st.plotly_chart(fig_channel, use_container_width=True)


# ── Automation Opportunities ─────────────────────────────────────────────────
st.markdown('<p class="section-header">🤖 Automation Opportunities</p>', unsafe_allow_html=True)

automation_strategies = {
    "order_status": {
        "title": "📦 Order Status → Auto-Track & Notify",
        "desc": (
            "Integrate with the logistics API to fetch real-time tracking info. "
            "Deploy an AI chatbot that instantly provides order status, tracking links, "
            "and estimated delivery dates. <b>Potential reduction: 80-90%</b> of manual effort."
        ),
    },
    "delivery_delay": {
        "title": "🚚 Delivery Delays → Proactive Alerts",
        "desc": (
            "Set up automated delay-detection by monitoring courier APIs. "
            "Send proactive SMS/email apology + updated ETA before customers complain. "
            "<b>Potential reduction: 60-70%</b> of delay complaints."
        ),
    },
    "refund_request": {
        "title": "💰 Refund Requests → Smart Triage",
        "desc": (
            "Auto-classify refund eligibility based on order age, return policy, and reason. "
            "Instantly process simple refunds; route complex cases to human agents. "
            "<b>Potential reduction: 50-60%</b> with automated approvals."
        ),
    },
    "product_issue": {
        "title": "🔧 Product Issues → Smart FAQ + Escalation",
        "desc": (
            "Deploy a knowledge-based chatbot to troubleshoot common product issues. "
            "Auto-generate replacement tickets for confirmed defects. "
            "<b>Potential reduction: 40-50%</b> of product-related tickets."
        ),
    },
    "subscription_issue": {
        "title": "🔄 Subscription Issues → Self-Service Portal",
        "desc": (
            "Build a self-service portal for pause, upgrade, cancel, and renewal management. "
            "Chatbot handles FAQ; only billing disputes go to humans. "
            "<b>Potential reduction: 70-80%</b> of subscription queries."
        ),
    },
    "payment_failure": {
        "title": "💳 Payment Failures → Auto-Reconcile",
        "desc": (
            "Integrate with payment gateway webhooks for real-time status. "
            "Auto-detect double charges and trigger instant refunds. "
            "<b>Potential reduction: 60-70%</b> of payment tickets."
        ),
    },
    "general_question": {
        "title": "❓ General Questions → AI Knowledge Base",
        "desc": (
            "Implement RAG (Retrieval-Augmented Generation) chatbot over product catalog, "
            "FAQ, and ingredient data. Answers most questions instantly. "
            "<b>Potential reduction: 85-95%</b> via AI chatbot."
        ),
    },
    "other": {
        "title": "📝 Other → Smart Routing",
        "desc": (
            "Use AI intent detection to re-classify or route to the right team. "
            "Continuously train the model on new query types. "
            "<b>Potential reduction: 30-40%</b> through better routing."
        ),
    },
}

for cat in filtered["category"].unique():
    strat = automation_strategies.get(cat, automation_strategies["other"])
    st.markdown(f"""
    <div class="auto-card">
        <h4>{strat['title']}</h4>
        <p>{strat['desc']}</p>
    </div>
    """, unsafe_allow_html=True)


# ── Raw Data Explorer ─────────────────────────────────────────────────────────
st.markdown('<p class="section-header">🔎 Query Explorer</p>', unsafe_allow_html=True)

display_df = filtered[["id", "message", "channel", "category", "confidence", "timestamp"]].copy()
display_df["confidence"] = display_df["confidence"].apply(lambda x: f"{x:.0%}")
display_df = display_df.sort_values("timestamp", ascending=False).reset_index(drop=True)

st.dataframe(display_df, use_container_width=True, height=400, hide_index=True)


# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    '<p style="text-align:center; color:#64748b; font-size:0.85rem;">'
    '🦁 Beastlife AI Customer Support System &bull; Powered by Gemini 2.5 Flash &bull; Built with Streamlit'
    '</p>',
    unsafe_allow_html=True,
)
