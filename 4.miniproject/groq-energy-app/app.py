import os

import streamlit as st
from dotenv import load_dotenv

from ai import MODELS, ask_groq, build_context
from data import DEFAULT_CSV, household_report, load_data, summary

load_dotenv()
st.set_page_config(page_title="Energy Usage Analyzer", page_icon="⚡", layout="wide")
st.title("⚡ Energy Usage Analyzer")

with st.sidebar:
    st.header("Settings")
    uploaded = st.file_uploader("Upload a CSV (optional)", type="csv")
    api_key = st.text_input("Groq API key", type="password") or os.getenv("GROQ_API_KEY", "")
    model = st.selectbox("Model", MODELS)

try:
    df = load_data(uploaded if uploaded is not None else DEFAULT_CSV)
except Exception as error:
    st.error(f"Could not load the CSV: {error}")
    st.stop()

houses = sorted(df["house_id"].astype(str).unique())
with st.sidebar:
    selected = st.multiselect("Households", houses, default=houses)
df = df[df["house_id"].astype(str).isin(selected)]
if df.empty:
    st.warning("Select at least one household.")
    st.stop()

info = summary(df)
report = household_report(df)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total kWh", f"{info['total_kwh']:,.2f}")
c2.metric("Households", info["households"])
c3.metric("Peak day kWh", info["peak_day"]["kwh_used"])
c4.metric("Rows", info["rows"])

overview, data_tab, ai_tab = st.tabs(["Charts", "Data", "Ask AI"])

with overview:
    left, right = st.columns(2)
    left.subheader("Total kWh by household")
    left.bar_chart(report["total_kwh"])
    right.subheader("AC hours vs kWh used")
    right.scatter_chart(df, x="ac_hours", y="kwh_used", color="house_id")
    st.subheader("Daily kWh trend")
    st.line_chart(df.pivot(index="date", columns="house_id", values="kwh_used"))

with data_tab:
    st.subheader("Household report")
    st.dataframe(report)
    st.subheader("Correlation with kWh used")
    st.json(info["correlation_with_kwh"])
    st.subheader("Records")
    st.dataframe(df, hide_index=True)
    st.download_button("Download report CSV", report.to_csv(), "household_report.csv", "text/csv")

with ai_tab:
    st.caption("Only summary numbers are sent to Groq. AI answers can be wrong, so check them.")
    with st.form("ask"):
        question = st.text_area(
            "Question",
            "Give 3 recommendations to reduce energy use, each backed by a number.",
        )
        submitted = st.form_submit_button("Ask Groq")
    if submitted:
        if not api_key:
            st.warning("Add your Groq API key in the sidebar or in a .env file.")
        elif not question.strip():
            st.warning("Type a question first.")
        else:
            try:
                with st.spinner("Thinking..."):
                    answer = ask_groq(api_key, model, build_context(info, report), question)
                st.markdown(answer)
            except Exception as error:
                st.error(f"Groq request failed: {error}")
