from pathlib import Path
from fastapi import FastAPI, Depends, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import desc
from .config import settings
from .database import Base, engine, get_db
from .models import Analysis
from .schemas import AnalysisOut
from .services.parsers import parse_evidence
from .services.analyzer import ai_analysis
from .services.jira import create_jira_draft

Base.metadata.create_all(bind=engine)
app = FastAPI(title="AI Test Intelligence Platform", version="1.0.0",
              description="AI-assisted test failure analysis and quality intelligence API")
app.add_middleware(CORSMiddleware, allow_origins=[x.strip() for x in settings.cors_origins.split(",")],
                   allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(__import__("sqlalchemy").text("SELECT 1"))
        return {"status": "ok", "database": "connected", "service": "ai-test-intelligence"}
    except Exception as exc:
        raise HTTPException(503, detail=f"Database unavailable: {exc}")

@app.post("/api/v1/evidence", response_model=AnalysisOut)
async def upload_evidence(file: UploadFile = File(...), db: Session = Depends(get_db)):
    raw = await file.read()
    limit = settings.max_upload_mb * 1024 * 1024
    if len(raw) > limit: raise HTTPException(413, detail=f"File exceeds {settings.max_upload_mb} MB limit")
    if not file.filename: raise HTTPException(400, detail="Filename is required")
    try:
        evidence = parse_evidence(file.filename, raw)
        result = await ai_analysis(evidence)
    except Exception as exc:
        raise HTTPException(400, detail=f"Could not parse evidence: {exc}")
    record = Analysis(filename=Path(file.filename).name[:255],
        framework=evidence.get("framework", "unknown"), test_name=evidence.get("test_name", "Unknown test"),
        status=evidence.get("status", "unknown"), category=result["category"],
        root_cause=result["root_cause"], confidence=result["confidence"],
        recommendation=result["recommendation"], evidence=result.get("evidence", {}),
        provider=result.get("provider", "rules"))
    db.add(record); db.commit(); db.refresh(record)
    return record

@app.get("/api/v1/analyses", response_model=list[AnalysisOut])
def list_analyses(limit: int = 50, db: Session = Depends(get_db)):
    return db.query(Analysis).order_by(desc(Analysis.created_at)).limit(min(max(limit, 1), 200)).all()

@app.get("/api/v1/analyses/{analysis_id}", response_model=AnalysisOut)
def get_analysis(analysis_id: int, db: Session = Depends(get_db)):
    record = db.get(Analysis, analysis_id)
    if not record: raise HTTPException(404, "Analysis not found")
    return record

@app.post("/api/v1/analyses/{analysis_id}/reanalyze", response_model=AnalysisOut)
async def reanalyze(analysis_id: int, db: Session = Depends(get_db)):
    record = db.get(Analysis, analysis_id)
    if not record: raise HTTPException(404, "Analysis not found")
    evidence = {"framework": record.framework, "test_name": record.test_name,
                "status": record.status, "log": record.evidence.get("log_excerpt", "")}
    result = await ai_analysis(evidence)
    record.category=result["category"]; record.root_cause=result["root_cause"]
    record.confidence=result["confidence"]; record.recommendation=result["recommendation"]
    record.provider=result["provider"]; db.commit(); db.refresh(record)
    return record

@app.post("/api/v1/analyses/{analysis_id}/jira-draft")
def jira_draft(analysis_id: int, db: Session = Depends(get_db)):
    record = db.get(Analysis, analysis_id)
    if not record: raise HTTPException(404, "Analysis not found")
    return create_jira_draft(record)

@app.get("/api/v1/metrics")
def metrics(db: Session = Depends(get_db)):
    rows = db.query(Analysis).all()
    total = len(rows)
    failures = sum(1 for x in rows if x.status == "failed")
    categories = {}
    for row in rows: categories[row.category] = categories.get(row.category, 0) + 1
    return {"total_analyses": total, "failed_tests": failures,
            "failure_rate": round(failures / total, 4) if total else 0, "categories": categories}
