import streamlit as st
from src.search import semantic_search
from src.ingest import load_and_ingest
from src.utils import summarize_results
import matplotlib.pyplot as plt

# Page config
st.set_page_config(page_title="Pharma CI Search", layout="wide")

# Title
st.title("Pharma Competitive Intelligence — Semantic Search")
st.caption("Powered by ChromaDB · Data source: data/pharma_insights.xlsx")

# Sidebar
with st.sidebar:
    st.header("Filters")

    indication = st.selectbox(
        "Indication",
        ["All","obesity","heart failure","hyperlipidemia","alzheimers","sickle cell disease","RSV prevention","NASH"]
    )

    phase = st.selectbox("Phase", ["All","1","2","3","4"])

    sentiment = st.selectbox("Sentiment", ["All","positive","neutral","negative","mixed"])

    insight_type = st.selectbox(
        "Insight type",
        ["All","efficacy","safety","access","kol_sentiment","pricing","regulatory"]
    )

    if st.button("Reload Excel data"):
        load_and_ingest()
        st.success("ChromaDB updated")

# Query
query = st.text_input("Enter your query", placeholder="e.g. obesity drug effectiveness")

# 🔥 FIXED (no slider)
n_results = 20

# Initialize
results = None

# SEARCH
if st.button("Search") and query:

    filters = {}
    if indication != "All":
        filters["indication"] = indication
    if phase != "All":
        filters["phase"] = phase
    if sentiment != "All":
        filters["sentiment"] = sentiment
    if insight_type != "All":
        filters["insight_type"] = insight_type

    results = semantic_search(
        query,
        n_results=n_results,
        filters=filters if filters else None
    )

    if not results:
        st.warning("No results found")

    else:
        # 🧠 SUMMARY
        st.subheader("🧠 AI Summary")
        st.write(summarize_results(results))

        # 🏆 LEADERBOARD
        st.subheader("🏆 Drug Activity Leaderboard")
        drug_count = {}
        for r in results:
            drug = r["drug_inn"]
            drug_count.setdefault(drug, 0)
            drug_count[drug] += 1

        sorted_drugs = sorted(drug_count.items(), key=lambda x: x[1], reverse=True)
        for d, c in sorted_drugs:
            st.write(f"{d}: {c} insights")

        # 📊 SENTIMENT BREAKDOWN
        st.subheader("📊 Sentiment Breakdown")
        sentiments = {"positive":0, "negative":0, "neutral":0, "mixed":0}
        for r in results:
            s = r["sentiment"]
            if s in sentiments:
                sentiments[s] += 1

        st.write(sentiments)

        # 📊 SENTIMENT CHART
        st.subheader("📊 Sentiment Chart")
        fig, ax = plt.subplots()
        ax.bar(sentiments.keys(), sentiments.values())
        ax.set_title("Sentiment Distribution")
        st.pyplot(fig)

        # 🔥 KEY TAKEAWAYS
        st.subheader("🔥 Key Takeaways")
        top_points = []

        for r in results:
            if "efficacy" in r["insight_type"]:
                top_points.append(f"{r['drug_inn']} shows strong efficacy")
            if r["sentiment"] == "negative":
                top_points.append(f"{r['drug_inn']} faces concerns")

        top_points = list(set(top_points))
        for p in top_points:
            st.write(f"• {p}")

        # 📄 DETAILED RESULTS
        st.subheader("🔍 Detailed Insights")

        for r in results:
            with st.expander(
                f"{r['drug_inn']} ({r['brand']}) · {r['insight_type']} · Score {r['score']}"
            ):
                st.write(r["text"])

                c = st.columns(5)
                c[0].metric("MoA", r["moa"])
                c[1].metric("Indication", r["indication"])
                c[2].metric("Phase", r["phase"])
                c[3].metric("Sentiment", r["sentiment"])
                c[4].metric("Source", r["source_name"])

                st.caption(f"{r['company']} · {r['date']}")