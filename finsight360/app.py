"""
FinSight360 - Interactive Corporate Credit Appraisal Portal
Backend API & Web Server (FastAPI + Uvicorn)
Author: FinSight360 Team (GL Bajaj IT / AKTU)
"""

import os
import json
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, Optional

from finsight360.core.ingestor import DataIngestionEngine
from finsight360.core.researcher import MultiAgentResearchEngine
from finsight360.core.engine import RecommendationEngine
from finsight360.core.visualizer import ExplainabilityVisualizer
from finsight360.core.cam_generator import CAMReportGenerator

app = FastAPI(title="FinSight360 Credit Appraisal Engine")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
DATA_FILE = os.path.join(BASE_DIR, "data", "synthetic_cases.json")

os.makedirs(STATIC_DIR, exist_ok=True)
os.makedirs(REPORTS_DIR, exist_ok=True)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# Core Engines
ingestor = DataIngestionEngine()
researcher = MultiAgentResearchEngine()
reco_engine = RecommendationEngine()
visualizer = ExplainabilityVisualizer(output_dir=STATIC_DIR)
cam_generator = CAMReportGenerator(output_dir=REPORTS_DIR)

def load_cases() -> Dict[str, Any]:
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

@app.get("/api/cases")
def get_cases():
    cases = load_cases()
    summary = []
    for cid, cdata in cases.items():
        summary.append({
            "id": cid,
            "name": cdata["name"],
            "cin": cdata["cin"],
            "sector": cdata["sector"],
            "requested_amount_cr": cdata["facility_requested"]["amount_cr"],
            "facility_type": cdata["facility_requested"]["type"]
        })
    return summary

@app.get("/api/cases/{case_id}")
def get_case_detail(case_id: str):
    cases = load_cases()
    if case_id not in cases:
        raise HTTPException(status_code=404, detail="Case not found")
    return cases[case_id]

class AppraisalRequest(BaseModel):
    case_id: str
    capacity_utilization_override: Optional[float] = None
    qualitative_notes_override: Optional[str] = None

@app.post("/api/appraise")
def run_appraisal(req: AppraisalRequest):
    cases = load_cases()
    if req.case_id not in cases:
        raise HTTPException(status_code=404, detail="Case not found")
    
    case_data = cases[req.case_id]

    # Apply qualitative overrides if provided
    if req.capacity_utilization_override is not None:
        case_data["qualitative_notes"]["capacity_utilization_pct"] = req.capacity_utilization_override
    if req.qualitative_notes_override:
        case_data["qualitative_notes"]["management_assessment"] = req.qualitative_notes_override

    # 1. Pillar 1: Ingestion & Reconciliation
    ingestion_result = ingestor.reconcile_gst_and_banking(
        case_data["gst_records"], case_data["bank_records"]
    )

    # 2. Pillar 2: Multi-Agent Deep Research & Notes
    research_result = researcher.evaluate_external_intelligence(
        case_data["external_research"], case_data["qualitative_notes"]
    )

    # 3. Pillar 3: 5 Cs Feature Scoring & SHAP
    appraisal = reco_engine.evaluate_credit(case_data, ingestion_result, research_result)
    appraisal["ingestion_metrics"] = ingestion_result["metrics"]

    # 4. Generate SHAP Waterfall Chart
    chart_filename = f"{req.case_id}_shap_waterfall.png"
    chart_path = visualizer.generate_shap_waterfall_chart(
        req.case_id,
        appraisal["base_expected_score"],
        appraisal["credit_score"],
        appraisal["shap_factors"]
    )

    # 5. Generate CAM Report
    pdf_path = cam_generator.generate_pdf_cam(case_data, appraisal, chart_path)
    pdf_filename = os.path.basename(pdf_path)

    return {
        "case_id": req.case_id,
        "case_name": case_data["name"],
        "cin": case_data["cin"],
        "sector": case_data["sector"],
        "facility_requested": case_data["facility_requested"],
        "pillar1_ingestion": ingestion_result,
        "pillar2_research": research_result,
        "pillar3_appraisal": appraisal,
        "chart_url": f"/static/{chart_filename}",
        "cam_pdf_url": f"/api/download-cam/{pdf_filename}"
    }

@app.get("/api/download-cam/{filename}")
def download_cam(filename: str):
    file_path = os.path.join(REPORTS_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Report file not found")
    return FileResponse(file_path, media_type="application/pdf", filename=filename)

@app.get("/", response_class=HTMLResponse)
def index_page():
    html_file = os.path.join(BASE_DIR, "templates", "index.html")
    with open(html_file, "r", encoding="utf-8") as f:
        return f.read()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("finsight360.app:app", host="127.0.0.1", port=8000, reload=True)
