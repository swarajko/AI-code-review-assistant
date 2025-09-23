"""
Configuration settings for the AI Code Review Assistant
"""

import os
from pathlib import Path

# Base configuration
BASE_DIR = Path(__file__).parent
MODELS_DIR = BASE_DIR / "models"
LOGS_DIR = BASE_DIR / "logs"
TEMP_DIR = BASE_DIR / "temp"
UPLOADS_DIR = BASE_DIR / "uploads"

# Create directories if they don't exist
for directory in [MODELS_DIR, LOGS_DIR, TEMP_DIR, UPLOADS_DIR]:
    directory.mkdir(exist_ok=True)

# Model configuration
MODEL_CONFIG = {
    "codebert_model": "microsoft/codebert-base",
    "cache_dir": str(MODELS_DIR),
    "use_gpu": os.getenv("USE_GPU", "false").lower() == "true",
    "max_length": 512,
    "batch_size": 8
}

# Analysis configuration
ANALYSIS_CONFIG = {
    "max_file_size": 10 * 1024 * 1024,  # 10MB
    "supported_extensions": [".py", ".js", ".java", ".cpp", ".c", ".cs", ".ts", ".jsx", ".tsx"],
    "max_lines": 10000,
    "timeout_seconds": 30
}

# Severity levels
SEVERITY_LEVELS = {
    "Critical": 4,
    "High": 3,
    "Medium": 2,
    "Low": 1
}

# Issue categories
ISSUE_CATEGORIES = [
    "Bug",
    "Security", 
    "Quality",
    "Style",
    "Performance",
    "Maintainability"
]

# Quality score thresholds
QUALITY_THRESHOLDS = {
    "excellent": 8.0,
    "good": 6.0,
    "fair": 4.0,
    "poor": 2.0
}

# Complexity thresholds
COMPLEXITY_THRESHOLDS = {
    "low": 5,
    "medium": 10,
    "high": 20,
    "very_high": 50
}

# API configuration
API_CONFIG = {
    "host": os.getenv("API_HOST", "0.0.0.0"),
    "port": int(os.getenv("API_PORT", "8000")),
    "title": "AI Code Review API",
    "description": "AI-powered code analysis and review service",
    "version": "1.0.0"
}

# Streamlit configuration
STREAMLIT_CONFIG = {
    "port": int(os.getenv("STREAMLIT_PORT", "8501")),
    "host": os.getenv("STREAMLIT_HOST", "localhost"),
    "theme": {
        "primaryColor": "#1f77b4",
        "backgroundColor": "#ffffff",
        "secondaryBackgroundColor": "#f0f2f6",
        "textColor": "#262730"
    }
}

# Logging configuration
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": str(LOGS_DIR / "app.log"),
    "max_size": 10 * 1024 * 1024,  # 10MB
    "backup_count": 5
}

# Security configuration
SECURITY_CONFIG = {
    "allowed_origins": ["*"],
    "max_upload_size": 10 * 1024 * 1024,  # 10MB
    "rate_limit": {
        "requests_per_minute": 60,
        "burst_size": 10
    }
}

# Performance configuration
PERFORMANCE_CONFIG = {
    "cache_ttl": 3600,  # 1 hour
    "max_concurrent_requests": 10,
    "request_timeout": 30,
    "model_cache_size": 100
}
