from functools import lru_cache

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse

from backend.document_loader import extract_text
from backend.models import AnalysisResult, ChatRequest, ChatResponse, UploadedDocument
from backend.reporting import create_excel, create_pdf
from backend.services import analyze_startup, answer_question
from backend.storage import AnalysisStore

app = FastAPI(title="VentureMind AI", version="1.0.0")


@lru_cache
def get_store() -> AnalysisStore:
    return AnalysisStore()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "venturemind-ai"}


@app.post("/analyze", response_model=AnalysisResult)
async def analyze(files: list[UploadFile] = File(...)) -> AnalysisResult:
    if not files:
        raise HTTPException(status_code=400, detail="Upload at least one startup document.")
    documents: list[UploadedDocument] = []
    for file in files:
        data = await file.read()
        text = extract_text(file.filename, data)
        documents.append(UploadedDocument(filename=file.filename, content_type=file.content_type, text=text))
    result = analyze_startup(documents)
    get_store().save(result)
    return result


@app.get("/analyses", response_model=list[AnalysisResult])
def list_analyses() -> list[AnalysisResult]:
    return get_store().list()


@app.get("/analyses/{analysis_id}", response_model=AnalysisResult)
def get_analysis(analysis_id: str) -> AnalysisResult:
    result = get_store().get(analysis_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    return result


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    result = get_store().get(request.analysis_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    return ChatResponse(analysis_id=request.analysis_id, answer=answer_question(result, request.question))


@app.get("/reports/{analysis_id}/pdf")
def report_pdf(analysis_id: str) -> FileResponse:
    result = get_store().get(analysis_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    path = create_pdf(result)
    return FileResponse(path, media_type="application/pdf", filename=f"{result.profile.startup_name}-vc-report.pdf")


@app.get("/reports/{analysis_id}/excel")
def report_excel(analysis_id: str) -> FileResponse:
    result = get_store().get(analysis_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    path = create_excel(result)
    return FileResponse(path, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", filename=f"{result.profile.startup_name}-analysis.xlsx")
