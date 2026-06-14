import re
from collections import Counter

from backend.models import (
    AnalysisResult,
    Competitor,
    FounderEvaluation,
    FundingPrediction,
    ImprovementCoach,
    RiskAssessment,
    StartupProfile,
    UploadedDocument,
    VCReport,
)


INDUSTRY_KEYWORDS = {
    "fintech": "FinTech",
    "payment": "FinTech",
    "health": "HealthTech",
    "clinic": "HealthTech",
    "education": "EdTech",
    "learning": "EdTech",
    "logistics": "Logistics",
    "supply chain": "Logistics",
    "climate": "ClimateTech",
    "energy": "ClimateTech",
    "ai": "AI / SaaS",
    "automation": "AI / SaaS",
    "saas": "SaaS",
    "marketplace": "Marketplace",
}

RISK_TERMS = {
    "financial_risks": ["burn", "runway", "cash", "margin", "debt", "loss"],
    "market_risks": ["competition", "crowded", "adoption", "churn", "pricing"],
    "regulatory_risks": ["regulation", "compliance", "privacy", "license", "gdpr", "hipaa"],
    "technology_risks": ["scalability", "security", "latency", "technical debt", "integration"],
}


def analyze_startup(documents: list[UploadedDocument]) -> AnalysisResult:
    combined_text = "\n\n".join(doc.text for doc in documents if doc.text).strip()
    lower = combined_text.lower()
    profile = _build_profile(combined_text, lower)
    competitors = _build_competitors(profile, lower)
    founder = _build_founder(lower)
    risks = _build_risks(lower)
    funding = _predict_funding(profile, founder, risks, competitors)
    report = _build_report(profile, competitors, founder, risks, funding)
    coach = _build_coach(profile, risks)

    return AnalysisResult(
        documents=[doc.filename for doc in documents],
        profile=profile,
        competitors=competitors,
        founder=founder,
        risks=risks,
        report=report,
        coach=coach,
        funding_prediction=funding,
        source_excerpt=combined_text[:1200] or "No extractable text was found in the uploaded files.",
        metadata={"analysis_mode": "local_due_diligence_engine"},
    )


def answer_question(result: AnalysisResult, question: str) -> str:
    q = question.lower()
    if "invest" in q:
        return f"{result.report.investment_recommendation} Risk rating: {result.risks.investment_risk_rating}."
    if "compare" in q or "competitor" in q:
        names = ", ".join(c.name for c in result.competitors)
        return f"Closest comparison set: {names}. The strongest signal is {result.competitors[0].rationale}"
    if "risk" in q:
        risks = result.risks.financial_risks + result.risks.market_risks + result.risks.regulatory_risks + result.risks.technology_risks
        return "Major risks: " + "; ".join(risks[:6])
    if "funding" in q:
        p = result.funding_prediction
        return f"Funding probabilities: Seed {p.seed_probability}%, Series A {p.series_a_probability}%, Series B {p.series_b_probability}%."
    return result.report.executive_summary


def _build_profile(text: str, lower: str) -> StartupProfile:
    startup_name = _extract_name(text)
    industry = next((label for key, label in INDUSTRY_KEYWORDS.items() if key in lower), "Technology")
    business_model = "B2B SaaS" if "saas" in lower or "enterprise" in lower else "Marketplace" if "marketplace" in lower else "Hybrid recurring revenue"
    funding_stage = _detect_stage(lower)
    return StartupProfile(
        startup_name=startup_name,
        industry=industry,
        business_model=business_model,
        revenue_streams=_detect_revenue_streams(lower),
        market_segment=_extract_market_segment(industry, lower),
        target_customers=_detect_customers(lower),
        funding_stage=funding_stage,
    )


def _build_competitors(profile: StartupProfile, lower: str) -> list[Competitor]:
    leaders = {
        "FinTech": ["Stripe", "Plaid", "Razorpay"],
        "HealthTech": ["Teladoc", "Doctolib", "Practo"],
        "EdTech": ["Coursera", "Udemy", "Duolingo"],
        "Logistics": ["Flexport", "ShipBob", "Delhivery"],
        "ClimateTech": ["Watershed", "Arcadia", "Persefoni"],
        "AI / SaaS": ["OpenAI", "Anthropic", "Notion AI"],
        "SaaS": ["Salesforce", "HubSpot", "Zoho"],
        "Marketplace": ["Uber", "Airbnb", "DoorDash"],
    }
    names = leaders.get(profile.industry, ["Microsoft", "Google", "Amazon"])
    base = 70 if "moat" in lower or "proprietary" in lower else 58
    return [
        Competitor(
            name=name,
            type="Direct Competitor" if index == 0 else "Indirect Competitor" if index == 1 else "Industry Leader",
            rationale=f"Relevant benchmark for {profile.industry} companies serving {profile.market_segment.lower()}.",
            strength_score=min(96, base + 8 + index * 3),
            market_position_score=min(95, base + 12 + index * 2),
            innovation_score=min(94, base + (10 if "ai" in lower else 4) + index),
        )
        for index, name in enumerate(names)
    ]


def _build_founder(lower: str) -> FounderEvaluation:
    score = 45
    score += 15 if any(term in lower for term in ["founder", "co-founder", "startup"]) else 0
    score += 15 if any(term in lower for term in ["ex-", "former", "previous", "serial"]) else 0
    score += 10 if any(term in lower for term in ["engineer", "technical", "cto", "phd"]) else 0
    score += 10 if any(term in lower for term in ["led", "managed", "director", "vp"]) else 0
    return FounderEvaluation(
        founder_experience="Founder history appears strong." if score >= 70 else "Founder history needs deeper validation.",
        technical_background="Technical capability detected." if "technical" in lower or "engineer" in lower or "cto" in lower else "Technical depth is not strongly evidenced in the documents.",
        leadership_history="Leadership signals are present." if score >= 65 else "Leadership history is lightly documented.",
        previous_ventures="Prior venture experience detected." if "serial" in lower or "previous venture" in lower else "No clear previous venture evidence found.",
        founder_credibility_score=min(score, 100),
    )


def _build_risks(lower: str) -> RiskAssessment:
    detected = {category: _matches(terms, lower) for category, terms in RISK_TERMS.items()}
    risk_count = sum(len(items) for items in detected.values())
    risk_score = min(100, 35 + risk_count * 8)
    rating = "Low" if risk_score < 45 else "Medium" if risk_score < 70 else "High"
    return RiskAssessment(
        financial_risks=detected["financial_risks"] or ["Revenue durability and cash runway require investor validation."],
        market_risks=detected["market_risks"] or ["Market size and customer adoption assumptions require validation."],
        regulatory_risks=detected["regulatory_risks"] or ["Regulatory exposure is unclear from supplied documents."],
        technology_risks=detected["technology_risks"] or ["Technical scalability and defensibility require diligence."],
        investment_risk_rating=rating,
        risk_score=risk_score,
    )


def _predict_funding(profile: StartupProfile, founder: FounderEvaluation, risks: RiskAssessment, competitors: list[Competitor]) -> FundingPrediction:
    competitor_signal = sum(c.innovation_score for c in competitors) // len(competitors)
    base = (founder.founder_credibility_score + competitor_signal + (100 - risks.risk_score)) // 3
    stage_bonus = 8 if profile.funding_stage in {"Seed", "Series A"} else 0
    return FundingPrediction(
        seed_probability=max(5, min(95, base + stage_bonus + 12)),
        series_a_probability=max(5, min(90, base + stage_bonus - 2)),
        series_b_probability=max(3, min(80, base - 18)),
    )


def _build_report(profile: StartupProfile, competitors: list[Competitor], founder: FounderEvaluation, risks: RiskAssessment, funding: FundingPrediction) -> VCReport:
    avg_competitor_strength = sum(c.strength_score for c in competitors) // len(competitors)
    recommendation = "Proceed to partner meeting with focused diligence." if risks.risk_score < 65 and founder.founder_credibility_score >= 65 else "Continue diligence before issuing a term sheet."
    return VCReport(
        executive_summary=f"{profile.startup_name} is a {profile.industry} startup with a {profile.business_model} model targeting {profile.market_segment.lower()}.",
        strengths=[
            f"Clear {profile.industry} positioning",
            f"Founder credibility score of {founder.founder_credibility_score}/100",
            f"Funding success signal: Seed {funding.seed_probability}%",
        ],
        weaknesses=[
            f"Investment risk rating is {risks.investment_risk_rating}",
            "Some assumptions depend on supplied document quality",
            f"Competitive benchmark strength averages {avg_competitor_strength}/100",
        ],
        market_opportunity=f"The opportunity is strongest where {profile.target_customers[0].lower()} need measurable ROI and faster adoption cycles.",
        risk_analysis=f"Risk score is {risks.risk_score}/100. Priority risks include {', '.join(risks.financial_risks[:2] + risks.market_risks[:2])}.",
        investment_recommendation=recommendation,
    )


def _build_coach(profile: StartupProfile, risks: RiskAssessment) -> ImprovementCoach:
    return ImprovementCoach(
        pricing_models=["Usage-based pricing", "Tiered subscription", "Enterprise annual contracts"],
        revenue_models=["Recurring SaaS revenue", "Implementation fees", "Premium analytics add-ons"],
        market_expansion_ideas=[f"Expand into adjacent {profile.industry} buyer segments", "Build channel partnerships", "Launch proof-of-value pilots"],
        product_improvements=["Add investor-grade KPI dashboards", "Clarify onboarding workflow", "Strengthen security and compliance documentation"],
    )


def _extract_name(text: str) -> str:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    for line in lines[:12]:
        match = re.search(r"(?:startup|company|venture)\s*name\s*[:\-]\s*(.+)", line, re.I)
        if match:
            return match.group(1).strip()[:80]
    for line in lines[:6]:
        clean = re.sub(r"[^A-Za-z0-9 &.-]", "", line).strip()
        if 2 <= len(clean.split()) <= 5 and len(clean) <= 60:
            return clean
    return "Uploaded Startup"


def _detect_stage(lower: str) -> str:
    for stage in ["series b", "series a", "seed", "pre-seed"]:
        if stage in lower:
            return stage.title().replace("Pre-Seed", "Pre-Seed")
    return "Seed"


def _detect_revenue_streams(lower: str) -> list[str]:
    streams = []
    if "subscription" in lower or "saas" in lower:
        streams.append("Subscription revenue")
    if "commission" in lower or "marketplace" in lower:
        streams.append("Transaction commission")
    if "license" in lower:
        streams.append("Licensing")
    if "service" in lower or "implementation" in lower:
        streams.append("Professional services")
    return streams or ["Recurring platform revenue", "Premium services"]


def _extract_market_segment(industry: str, lower: str) -> str:
    if "enterprise" in lower:
        return f"Enterprise {industry}"
    if "smb" in lower or "small business" in lower:
        return f"SMB {industry}"
    if "consumer" in lower or "b2c" in lower:
        return f"Consumer {industry}"
    return f"Mid-market {industry}"


def _detect_customers(lower: str) -> list[str]:
    customers = []
    if "enterprise" in lower:
        customers.append("Enterprise buyers")
    if "smb" in lower or "small business" in lower:
        customers.append("Small and medium businesses")
    if "consumer" in lower or "users" in lower:
        customers.append("Consumers")
    if "developer" in lower:
        customers.append("Developers")
    return customers or ["Business decision makers", "Operations teams"]


def _matches(terms: list[str], lower: str) -> list[str]:
    found = [f"Document mentions {term}-related exposure." for term in terms if term in lower]
    if found:
        return found
    words = re.findall(r"[a-z]{4,}", lower)
    common = Counter(words).most_common(5)
    return [f"Assumption sensitivity around {common[0][0]}." ] if common else []
