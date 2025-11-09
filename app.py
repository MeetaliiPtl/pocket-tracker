# app.py
import streamlit as st
import pandas as pd
from datetime import datetime
import plotly.express as px
from pathlib import Path

# ---------- Config ----------
DATA_FILE = Path("expenses.csv")
st.set_page_config(page_title="Pocket Tracker", layout="wide", initial_sidebar_state="expanded")

# Cute pastel theme via custom CSS
st.markdown(
    """
    <style>
    .reportview-container {
        background: linear-gradient(180deg, #fff7fb 0%, #fffefe 100%);
    }
    .stApp {
        font-family: "Inter", system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial;
    }
    .title {
        color: #7b3f8f;
    }
    .card {
        background: #ffffff;
        border-radius: 12px;
        padding: 16px;
        box-shadow: 0 6px 18px rgba(123,63,143,0.06);
    }
    .small {
        color: #8a6ea3;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- Helpers ----------
def ensure_datafile():
    if not DATA_FILE.exists():
        DATA_FILE.write_text("date,amount,category,description\n")

def load_data():
    ensure_datafile()
    df = pd.read_csv(DATA_FILE, parse_dates=["date"])
    return df

def save_row(date, amount, category, description):
    mode = "a"
    header = False
    with open(DATA_FILE, mode, newline="") as f:
        f.write(f"{date},{amount},{category},{description}\n")

def add_expense_ui():
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("🌈 Add expense")
    with st.form("add_expense", clear_on_submit=True):
        col1, col2 = st.columns([2, 1])
        with col1:
            description = st.text_input("Description", placeholder="e.g., Coffee with Riya")
            category = st.selectbox("Category", ["Food", "Travel", "Shopping", "Bills", "Other"])
        with col2:
            amount = st.number_input("Amount (₹)", min_value=0.0, format="%.2f")
            date = st.date_input("Date", value=datetime.today())
        submitted = st.form_submit_button("✨ Add expense")
        if submitted:
            save_row(date.strftime("%Y-%m-%d"), f"{amount:.2f}", category, description)
            st.success("✨ Expense added! You're doing amazing 💖")
    st.markdown("</div>", unsafe_allow_html=True)

def show_table(df):
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("📚 All expenses")
    if df.empty:
        st.info("No expenses yet — add your first one!")
    else:
        display = df.copy()
        display["date"] = display["date"].dt.strftime("%Y-%m-%d")
        st.dataframe(display.sort_values("date", ascending=False).reset_index(drop=True), use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

def monthly_summary(df):
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("💗 Monthly Summary")
    if df.empty:
        st.info("No data to show.")
        st.markdown("</div>", unsafe_allow_html=True)
        return

    # filter by selected month
    months = df["date"].dt.to_period("M").astype(str).sort_values(ascending=False).unique().tolist()
    default_month = months[0] if months else datetime.today().strftime("%Y-%m")
    selected = st.selectbox("Select month", months, index=0)
    month_df = df[df["date"].dt.strftime("%Y-%m") == selected]

    total = month_df["amount"].sum()
    st.metric(label=f"Total spent in {selected}", value=f"₹{total:.2f}")

    # category breakdown
    cat = month_df.groupby("category")["amount"].sum().reset_index()
    if not cat.empty:
        fig = px.pie(cat, names="category", values="amount",
                     color_discrete_sequence=["#f6c1e8", "#ffd7a6", "#c7e6f3", "#d7fbe8", "#f0d7ff"])
        fig.update_layout(margin=dict(t=10, b=10, l=10, r=10), legend_title_text="")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No expenses in this month.")

    st.markdown("</div>", unsafe_allow_html=True)

# ---------- Layout ----------
st.markdown("<h1 class='title'>🎀 Pocket Tracker — Web Dashboard</h1>", unsafe_allow_html=True)
st.markdown("<p class='small'>Your soft little financial friend — pretty, pastel & useful ✨</p>", unsafe_allow_html=True)

left, right = st.columns([1, 2])

with left:
    add_expense_ui()
    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("Quick Filters")
    df_all = load_data()
    if not df_all.empty:
        cats = df_all["category"].unique().tolist()
    else:
        cats = ["Food", "Travel", "Shopping", "Bills", "Other"]
    chosen_cat = st.selectbox("Filter by category", ["All"] + cats)
    st.markdown("</div>", unsafe_allow_html=True)

with right:
    df = load_data()
    if chosen_cat != "All":
        df = df[df["category"] == chosen_cat]
    show_table(df)
    monthly_summary(load_data())
