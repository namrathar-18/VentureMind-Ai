from pathlib import Path

import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

from backend.config import get_settings
from backend.models import AnalysisResult


def create_pdf(result: AnalysisResult) -> Path:
    path = get_settings().storage_dir / "reports" / f"{result.id}.pdf"
    c = canvas.Canvas(str(path), pagesize=letter)
    width, height = letter
    y = height - 48
    c.setFont("Helvetica-Bold", 16)
    c.drawString(48, y, f"VentureMind AI Report: {result.profile.startup_name}")
    y -= 30
    c.setFont("Helvetica", 10)
    sections = {
        "Executive Summary": result.report.executive_summary,
        "Strengths": "; ".join(result.report.strengths),
        "Weaknesses": "; ".join(result.report.weaknesses),
        "Market Opportunity": result.report.market_opportunity,
        "Risk Analysis": result.report.risk_analysis,
        "Investment Recommendation": result.report.investment_recommendation,
    }
    for title, body in sections.items():
        if y < 90:
            c.showPage()
            y = height - 48
            c.setFont("Helvetica", 10)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(48, y, title)
        y -= 16
        c.setFont("Helvetica", 10)
        for line in _wrap(body, 95):
            c.drawString(48, y, line)
            y -= 13
        y -= 8
    c.save()
    return path


def create_excel(result: AnalysisResult) -> Path:
    path = get_settings().storage_dir / "reports" / f"{result.id}.xlsx"
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        pd.DataFrame([result.profile.model_dump()]).to_excel(writer, sheet_name="Startup Profile", index=False)
        pd.DataFrame([c.model_dump() for c in result.competitors]).to_excel(writer, sheet_name="Competitors", index=False)
        pd.DataFrame([result.founder.model_dump()]).to_excel(writer, sheet_name="Founder", index=False)
        pd.DataFrame([result.risks.model_dump()]).to_excel(writer, sheet_name="Risks", index=False)
        pd.DataFrame([result.funding_prediction.model_dump()]).to_excel(writer, sheet_name="Funding", index=False)
    return path


def _wrap(text: str, width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current: list[str] = []
    for word in words:
        if len(" ".join(current + [word])) > width:
            lines.append(" ".join(current))
            current = [word]
        else:
            current.append(word)
    if current:
        lines.append(" ".join(current))
    return lines
