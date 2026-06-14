import os

import requests
import streamlit as st


BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
PUBLIC_BACKEND_URL = os.getenv("PUBLIC_BACKEND_URL", BACKEND_URL)

st.set_page_config(page_title="VentureMind AI", page_icon="VM", layout="wide")

st.markdown(
    """
    <style>
    .block-container { padding-top: 1.4rem; }
    [data-testid="stMetricValue"] { font-size: 1.45rem; }
    .vm-panel { border: 1px solid #dde3ea; border-radius: 8px; padding: 1rem; background: #ffffff; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("VentureMind AI")
st.caption("AI-powered startup due diligence and investment intelligence")

left, right = st.columns([0.36, 0.64], gap="large")

with left:
    st.subheader("Document Upload Center")
    files = st.file_uploader(
        "Upload pitch decks, financial statements, business plans, or market research",
        type=["pdf", "ppt", "pptx", "doc", "docx", "xls", "xlsx", "csv", "txt", "md"],
        accept_multiple_files=True,
    )
    analyze_clicked = st.button("Run VC Analysis", type="primary", use_container_width=True)

    st.subheader("Previous Analyses")
    try:
        previous = requests.get(f"{BACKEND_URL}/analyses", timeout=4).json()
    except requests.RequestException:
        previous = []
        st.info("Start the FastAPI backend to load previous analyses.")

    selected_id = None
    if previous:
        options = {f"{item['profile']['startup_name']} - {item['created_at'][:10]}": item["id"] for item in previous}
        selected_label = st.selectbox("Open analysis", list(options))
        selected_id = options[selected_label]

result = None

if analyze_clicked and files:
    payload = [("files", (file.name, file.getvalue(), file.type or "application/octet-stream")) for file in files]
    with st.spinner("Analyzing startup documents..."):
        response = requests.post(f"{BACKEND_URL}/analyze", files=payload, timeout=120)
    if response.ok:
        result = response.json()
        st.success("Analysis complete.")
    else:
        st.error(response.text)
elif selected_id:
    try:
        result = requests.get(f"{BACKEND_URL}/analyses/{selected_id}", timeout=8).json()
    except requests.RequestException as exc:
        st.error(f"Could not load analysis: {exc}")

with right:
    if not result:
        st.subheader("Investment Intelligence Workspace")
        st.write("Upload startup documents to generate an investor-grade due diligence report.")
        st.write("The report includes competitor scoring, founder credibility, risk rating, funding prediction, and coaching recommendations.")
    else:
        profile = result["profile"]
        risks = result["risks"]
        founder = result["founder"]
        funding = result["funding_prediction"]

        st.subheader(profile["startup_name"])
        metrics = st.columns(4)
        metrics[0].metric("Industry", profile["industry"])
        metrics[1].metric("Funding Stage", profile["funding_stage"])
        metrics[2].metric("Founder Score", f"{founder['founder_credibility_score']}/100")
        metrics[3].metric("Risk Rating", risks["investment_risk_rating"])

        tabs = st.tabs(["VC Report", "Competitors", "Risks", "Coach", "Copilot", "Exports"])

        with tabs[0]:
            report = result["report"]
            st.markdown(f"**Executive Summary**\n\n{report['executive_summary']}")
            c1, c2 = st.columns(2)
            c1.markdown("**Strengths**")
            c1.write("\n".join(f"- {item}" for item in report["strengths"]))
            c2.markdown("**Weaknesses**")
            c2.write("\n".join(f"- {item}" for item in report["weaknesses"]))
            st.markdown(f"**Market Opportunity**\n\n{report['market_opportunity']}")
            st.markdown(f"**Investment Recommendation**\n\n{report['investment_recommendation']}")

        with tabs[1]:
            st.dataframe(result["competitors"], use_container_width=True, hide_index=True)

        with tabs[2]:
            st.progress(risks["risk_score"] / 100)
            st.write(f"Risk score: {risks['risk_score']}/100")
            for label, key in [
                ("Financial Risks", "financial_risks"),
                ("Market Risks", "market_risks"),
                ("Regulatory Risks", "regulatory_risks"),
                ("Technology Risks", "technology_risks"),
            ]:
                st.markdown(f"**{label}**")
                st.write("\n".join(f"- {item}" for item in risks[key]))

        with tabs[3]:
            coach = result["coach"]
            for label, key in [
                ("Better Pricing Models", "pricing_models"),
                ("Better Revenue Models", "revenue_models"),
                ("Market Expansion Ideas", "market_expansion_ideas"),
                ("Product Improvements", "product_improvements"),
            ]:
                st.markdown(f"**{label}**")
                st.write("\n".join(f"- {item}" for item in coach[key]))

        with tabs[4]:
            question = st.text_input("Ask the VC Copilot", placeholder="Should I invest?")
            if st.button("Ask", use_container_width=True) and question:
                response = requests.post(
                    f"{BACKEND_URL}/chat",
                    json={"analysis_id": result["id"], "question": question},
                    timeout=20,
                )
                if response.ok:
                    st.write(response.json()["answer"])
                else:
                    st.error(response.text)
            st.markdown("**Funding Success Predictor**")
            st.write(f"Seed Funding: {funding['seed_probability']}%")
            st.write(f"Series A: {funding['series_a_probability']}%")
            st.write(f"Series B: {funding['series_b_probability']}%")

        with tabs[5]:
            pdf_url = f"{PUBLIC_BACKEND_URL}/reports/{result['id']}/pdf"
            excel_url = f"{PUBLIC_BACKEND_URL}/reports/{result['id']}/excel"
            st.link_button("Download PDF Report", pdf_url, use_container_width=True)
            st.link_button("Download Excel Workbook", excel_url, use_container_width=True)
