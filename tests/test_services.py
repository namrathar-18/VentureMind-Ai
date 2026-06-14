from backend.models import UploadedDocument
from backend.services import analyze_startup, answer_question


def test_analyze_startup_generates_vc_outputs():
    result = analyze_startup(
        [
            UploadedDocument(
                filename="deck.txt",
                content_type="text/plain",
                text="Company Name: FinPilot AI\nAI fintech SaaS for enterprise finance teams. Seed stage. Founder is a former CTO with previous venture experience. Subscription revenue with cash runway and compliance risks.",
            )
        ]
    )

    assert result.profile.startup_name == "FinPilot AI"
    assert result.profile.industry == "FinTech"
    assert result.founder.founder_credibility_score >= 70
    assert result.risks.investment_risk_rating in {"Medium", "High"}
    assert result.funding_prediction.seed_probability > 0


def test_copilot_answers_risk_question():
    result = analyze_startup([UploadedDocument(filename="deck.txt", text="AI SaaS startup with burn and churn risk.")])

    answer = answer_question(result, "What are the major risks?")

    assert "Major risks" in answer
