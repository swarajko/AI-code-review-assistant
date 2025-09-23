from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
from code_reviewer import CodeReviewer
import tempfile
import os

# Initialize FastAPI app
app = FastAPI(
    title="AI Code Review API",
    description="AI-powered code analysis and review service",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize code reviewer
reviewer = CodeReviewer()

# Request/Response models
class CodeAnalysisRequest(BaseModel):
    code: str
    filename: Optional[str] = "code.py"
    analysis_types: Optional[List[str]] = ["Bug Detection", "Security Scan", "Code Quality"]
    language: Optional[str] = "Auto-detect"

class CodeAnalysisResponse(BaseModel):
    filename: str
    language: str
    issues: List[dict]
    metrics: dict
    quality_score: float
    complexity_score: float
    recommendations: List[str]

class HealthResponse(BaseModel):
    status: str
    message: str
    version: str

@app.get("/", response_model=HealthResponse)
async def root():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        message="AI Code Review API is running",
        version="1.0.0"
    )

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Detailed health check"""
    return HealthResponse(
        status="healthy",
        message="All systems operational",
        version="1.0.0"
    )

@app.post("/analyze", response_model=CodeAnalysisResponse)
async def analyze_code(request: CodeAnalysisRequest):
    """
    Analyze code for bugs, security issues, and quality metrics
    
    Args:
        request: Code analysis request containing code and analysis options
        
    Returns:
        Comprehensive analysis results
    """
    try:
        results = reviewer.analyze_code(
            code=request.code,
            filename=request.filename,
            analysis_types=request.analysis_types,
            language=request.language
        )
        
        return CodeAnalysisResponse(**results)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@app.post("/analyze-file", response_model=CodeAnalysisResponse)
async def analyze_file(
    file: UploadFile = File(...),
    analysis_types: Optional[str] = "Bug Detection,Security Scan,Code Quality",
    language: Optional[str] = "Auto-detect"
):
    """
    Analyze uploaded code file
    
    Args:
        file: Uploaded code file
        analysis_types: Comma-separated list of analysis types
        language: Programming language (optional)
        
    Returns:
        Analysis results for the uploaded file
    """
    try:
        # Read file content
        content = await file.read()
        code = content.decode('utf-8')
        
        # Parse analysis types
        analysis_list = [t.strip() for t in analysis_types.split(',')]
        
        # Perform analysis
        results = reviewer.analyze_code(
            code=code,
            filename=file.filename,
            analysis_types=analysis_list,
            language=language
        )
        
        return CodeAnalysisResponse(**results)
    
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="File must be a text file with UTF-8 encoding")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File analysis failed: {str(e)}")

@app.get("/analysis-types")
async def get_analysis_types():
    """Get available analysis types"""
    return {
        "analysis_types": [
            "Bug Detection",
            "Security Scan", 
            "Code Quality",
            "Style Check",
            "Complexity Analysis"
        ],
        "languages": [
            "Auto-detect",
            "Python",
            "JavaScript", 
            "Java",
            "C++",
            "C#",
            "TypeScript"
        ]
    }

@app.get("/metrics")
async def get_system_metrics():
    """Get system performance metrics"""
    return {
        "models_loaded": reviewer.bug_detector is not None,
        "supported_languages": ["Python", "JavaScript", "Java", "C++", "C#", "TypeScript"],
        "analysis_capabilities": [
            "Bug detection using AI models",
            "Security vulnerability scanning",
            "Code quality metrics",
            "Style and convention checking",
            "Complexity analysis"
        ]
    }

if __name__ == "__main__":
    uvicorn.run(
        "api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
