"""
TrueMass - Mass Balance Evaluation System
FastAPI Backend Application
"""
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime
import os
import json

from database import (
    init_database, get_db,
    create_study, get_all_studies, get_study_by_id, update_study_status,
    create_sample, get_samples_by_study, get_sample_by_id,
    save_analysis_result, get_analysis_results, get_latest_study_analysis,
    get_dashboard_stats
)
from models import MassBalanceCalculator, InterpretationEngine, ComparativeAnalyzer
from mock_data import seed_database

# ==================== Pydantic Models ====================

class DegradantInput(BaseModel):
    name: str
    percent: float
    rrt: Optional[float] = None

class StudyCreate(BaseModel):
    name: str
    api_name: str
    description: Optional[str] = ""
    analyst: Optional[str] = ""

class SampleCreate(BaseModel):
    study_id: int
    stress_condition: str
    time_point: str
    initial_api_percent: float = 100.0
    final_api_percent: float
    degradants: List[DegradantInput]
    theoretical_mass: float = 100.0
    recovered_mass: Optional[float] = None

class AnalysisRequest(BaseModel):
    study_id: int
    sample_ids: Optional[List[int]] = None

class ThresholdConfig(BaseModel):
    smb_pass: float = 98.0
    smb_warning: float = 95.0
    amb_pass: float = 98.0
    amb_warning: float = 95.0
    ambd_pass: float = 2.0
    ambd_warning: float = 5.0
    rmb_pass: float = 98.0
    rmb_warning: float = 95.0
    rmbd_pass: float = 2.0
    rmbd_warning: float = 5.0

# ==================== FastAPI App ====================

app = FastAPI(
    title="TrueMass API",
    description="Mass Balance Evaluation System for Forced Degradation Studies",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files (frontend)
frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")

# Initialize components
calculator = MassBalanceCalculator()
engine = InterpretationEngine(calculator)

# ==================== Startup Events ====================

@app.on_event("startup")
async def startup_event():
    """Initialize database and seed with mock data on startup"""
    init_database()
    # Check if database is empty, if so seed it
    stats = get_dashboard_stats()
    if stats['total_studies'] == 0:
        print("🌱 Seeding database with mock data...")
        seed_database()
        print("✅ Database seeded successfully!")

# ==================== Root & Static Routes ====================

@app.get("/", include_in_schema=False)
async def root():
    """Serve the main dashboard"""
    index_path = os.path.join(frontend_path, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return JSONResponse({
        "message": "TrueMass API",
        "version": "1.0.0",
        "docs": "/docs"
    })

@app.get("/analysis", include_in_schema=False)
async def analysis_page():
    """Serve analysis page"""
    path = os.path.join(frontend_path, "analysis.html")
    if os.path.exists(path):
        return FileResponse(path)
    raise HTTPException(status_code=404, detail="Page not found")

@app.get("/studies", include_in_schema=False)
async def studies_page():
    """Serve studies page"""
    path = os.path.join(frontend_path, "studies.html")
    if os.path.exists(path):
        return FileResponse(path)
    raise HTTPException(status_code=404, detail="Page not found")

@app.get("/reports", include_in_schema=False)
async def reports_page():
    """Serve reports page"""
    path = os.path.join(frontend_path, "reports.html")
    if os.path.exists(path):
        return FileResponse(path)
    raise HTTPException(status_code=404, detail="Page not found")

# ==================== Dashboard API ====================

@app.get("/api/dashboard/stats")
async def dashboard_stats():
    """Get dashboard statistics"""
    return get_dashboard_stats()

@app.get("/api/dashboard/summary")
async def dashboard_summary():
    """Get comprehensive dashboard summary with all metrics"""
    stats = get_dashboard_stats()
    studies = get_all_studies()
    
    # Calculate additional metrics
    all_results = []
    for study in studies:
        results = get_analysis_results(study['id'])
        all_results.extend(results)
    
    # Mass balance averages
    if all_results:
        smb_avg = sum(r['smb_value'] for r in all_results if r['smb_value']) / len(all_results)
        amb_avg = sum(r['amb_value'] for r in all_results if r['amb_value']) / len(all_results)
        rmb_avg = sum(r['rmb_value'] for r in all_results if r['rmb_value']) / len(all_results)
    else:
        smb_avg = amb_avg = rmb_avg = 0
    
    return {
        **stats,
        'mass_balance_averages': {
            'smb': round(smb_avg, 1),
            'amb': round(amb_avg, 1),
            'rmb': round(rmb_avg, 1)
        },
        'studies_summary': [
            {
                'id': s['id'],
                'name': s['name'],
                'api_name': s['api_name'],
                'sample_count': s['sample_count'],
                'status': s['status']
            } for s in studies[:10]
        ]
    }

# ==================== Studies API ====================

@app.get("/api/studies")
async def list_studies():
    """Get all studies with sample counts"""
    return get_all_studies()

@app.get("/api/studies/{study_id}")
async def get_study(study_id: int):
    """Get a single study with all its data"""
    study = get_study_by_id(study_id)
    if not study:
        raise HTTPException(status_code=404, detail="Study not found")
    
    samples = get_samples_by_study(study_id)
    results = get_analysis_results(study_id)
    
    return {
        **study,
        'samples': samples,
        'analysis_results': results
    }

@app.post("/api/studies")
async def create_new_study(study: StudyCreate):
    """Create a new study"""
    study_id = create_study(
        name=study.name,
        api_name=study.api_name,
        description=study.description,
        analyst=study.analyst
    )
    return {"id": study_id, "message": "Study created successfully"}

@app.put("/api/studies/{study_id}/status")
async def update_status(study_id: int, status: str):
    """Update study status"""
    update_study_status(study_id, status)
    return {"message": "Status updated"}

# ==================== Samples API ====================

@app.get("/api/samples/{sample_id}")
async def get_sample(sample_id: int):
    """Get a single sample"""
    sample = get_sample_by_id(sample_id)
    if not sample:
        raise HTTPException(status_code=404, detail="Sample not found")
    return sample

@app.post("/api/samples")
async def create_new_sample(sample: SampleCreate):
    """Create a new sample"""
    degradants_list = [d.dict() for d in sample.degradants]
    
    sample_id = create_sample(
        study_id=sample.study_id,
        stress_condition=sample.stress_condition,
        time_point=sample.time_point,
        initial_api=sample.initial_api_percent,
        final_api=sample.final_api_percent,
        degradants=degradants_list,
        theoretical_mass=sample.theoretical_mass,
        recovered_mass=sample.recovered_mass
    )
    return {"id": sample_id, "message": "Sample created successfully"}

@app.get("/api/studies/{study_id}/samples")
async def get_study_samples(study_id: int):
    """Get all samples for a study"""
    return get_samples_by_study(study_id)

# ==================== Analysis API ====================

@app.post("/api/analyze")
async def run_analysis(request: AnalysisRequest):
    """Run mass balance analysis on a study or specific samples"""
    study = get_study_by_id(request.study_id)
    if not study:
        raise HTTPException(status_code=404, detail="Study not found")
    
    samples = get_samples_by_study(request.study_id)
    if not samples:
        raise HTTPException(status_code=400, detail="No samples found for this study")
    
    # Filter samples if specific IDs provided
    if request.sample_ids:
        samples = [s for s in samples if s['id'] in request.sample_ids]
    
    results = []
    for sample in samples:
        # Prepare sample data for analysis
        sample_data = {
            'initial_api_percent': sample['initial_api_percent'],
            'final_api_percent': sample['final_api_percent'],
            'total_degradants_percent': sample['total_degradants_percent'],
            'theoretical_mass': sample['theoretical_mass'],
            'recovered_mass': sample['recovered_mass'],
            'stress_condition': sample['stress_condition'],
            'time_point': sample['time_point']
        }
        
        # Run analysis
        result = engine.analyze_sample(sample_data)
        
        # Save result
        save_analysis_result(request.study_id, sample['id'], result)
        
        results.append({
            'sample_id': sample['id'],
            'stress_condition': sample['stress_condition'],
            **result
        })
    
    # Get study-level analysis
    study_analysis = engine.analyze_study([{
        'initial_api_percent': s['initial_api_percent'],
        'final_api_percent': s['final_api_percent'],
        'total_degradants_percent': s['total_degradants_percent'],
        'theoretical_mass': s['theoretical_mass'],
        'recovered_mass': s['recovered_mass'],
        'stress_condition': s['stress_condition'],
        'time_point': s['time_point']
    } for s in samples])
    
    return {
        'study_id': request.study_id,
        'study_name': study['name'],
        'sample_results': results,
        'study_summary': study_analysis
    }

@app.get("/api/analyze/sample/{sample_id}")
async def analyze_single_sample(sample_id: int):
    """Analyze a single sample"""
    sample = get_sample_by_id(sample_id)
    if not sample:
        raise HTTPException(status_code=404, detail="Sample not found")
    
    sample_data = {
        'initial_api_percent': sample['initial_api_percent'],
        'final_api_percent': sample['final_api_percent'],
        'total_degradants_percent': sample['total_degradants_percent'],
        'theoretical_mass': sample['theoretical_mass'],
        'recovered_mass': sample['recovered_mass']
    }
    
    result = engine.analyze_sample(sample_data)
    return {
        'sample_id': sample_id,
        'stress_condition': sample['stress_condition'],
        'time_point': sample['time_point'],
        **result
    }

@app.get("/api/results/{study_id}")
async def get_study_results(study_id: int):
    """Get all analysis results for a study"""
    results = get_analysis_results(study_id)
    if not results:
        raise HTTPException(status_code=404, detail="No results found for this study")
    return results

@app.get("/api/results/{study_id}/latest")
async def get_latest_results(study_id: int):
    """Get the most recent analysis for a study"""
    result = get_latest_study_analysis(study_id)
    if not result:
        raise HTTPException(status_code=404, detail="No results found")
    return result

# ==================== Recommendations API ====================

@app.get("/api/recommendations/{study_id}")
async def get_recommendations(study_id: int):
    """Get recommendations for a study based on analysis"""
    results = get_analysis_results(study_id)
    if not results:
        raise HTTPException(status_code=404, detail="No analysis results found")
    
    # Aggregate all recommendations
    all_recommendations = []
    for result in results:
        recs = result.get('recommendations', [])
        for rec in recs:
            rec['source_condition'] = result.get('stress_condition', 'Unknown')
            all_recommendations.append(rec)
    
    # Sort by priority
    priority_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3, 'info': 4}
    all_recommendations.sort(key=lambda x: priority_order.get(x.get('priority', 'info'), 5))
    
    return {
        'study_id': study_id,
        'total_recommendations': len(all_recommendations),
        'recommendations': all_recommendations
    }

# ==================== Comparative Analysis API ====================

@app.get("/api/compare/{study_id}")
async def compare_conditions(study_id: int):
    """Compare mass balance across different stress conditions"""
    samples = get_samples_by_study(study_id)
    if not samples:
        raise HTTPException(status_code=404, detail="No samples found")
    
    results_by_condition = {}
    for sample in samples:
        sample_data = {
            'initial_api_percent': sample['initial_api_percent'],
            'final_api_percent': sample['final_api_percent'],
            'total_degradants_percent': sample['total_degradants_percent'],
            'theoretical_mass': sample['theoretical_mass'],
            'recovered_mass': sample['recovered_mass']
        }
        result = engine.analyze_sample(sample_data)
        results_by_condition[sample['stress_condition']] = result
    
    comparison = ComparativeAnalyzer.compare_conditions(results_by_condition)
    return comparison

# ==================== Calculator API (Direct Calculation) ====================

@app.post("/api/calculate")
async def calculate_mass_balance(
    initial_api_percent: float = 100.0,
    final_api_percent: float = Query(..., description="Final API percentage"),
    total_degradants_percent: float = Query(..., description="Sum of all degradants"),
    theoretical_mass: float = 100.0,
    recovered_mass: Optional[float] = None
):
    """Direct mass balance calculation without saving"""
    if recovered_mass is None:
        recovered_mass = final_api_percent + total_degradants_percent
    
    sample_data = {
        'initial_api_percent': initial_api_percent,
        'final_api_percent': final_api_percent,
        'total_degradants_percent': total_degradants_percent,
        'theoretical_mass': theoretical_mass,
        'recovered_mass': recovered_mass
    }
    
    result = engine.analyze_sample(sample_data)
    return result

# ==================== Utility API ====================

@app.get("/api/thresholds")
async def get_thresholds():
    """Get current validation thresholds"""
    return {
        'smb_pass': calculator.thresholds.smb_pass,
        'smb_warning': calculator.thresholds.smb_warning,
        'amb_pass': calculator.thresholds.amb_pass,
        'amb_warning': calculator.thresholds.amb_warning,
        'ambd_pass': calculator.thresholds.ambd_pass,
        'ambd_warning': calculator.thresholds.ambd_warning,
        'rmb_pass': calculator.thresholds.rmb_pass,
        'rmb_warning': calculator.thresholds.rmb_warning,
        'rmbd_pass': calculator.thresholds.rmbd_pass,
        'rmbd_warning': calculator.thresholds.rmbd_warning
    }

@app.post("/api/reset-demo")
async def reset_demo_data():
    """Reset database with fresh demo data"""
    result = seed_database()
    return {"message": "Demo data reset successfully", **result}

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "TrueMass API",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat()
    }

# ==================== Main ====================

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting TrueMass API Server...")
    print("📊 Dashboard: http://localhost:8000")
    print("📚 API Docs: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
