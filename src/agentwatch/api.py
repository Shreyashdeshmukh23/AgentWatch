"""Production-ready FastAPI service for AgentWatch failure prediction."""

import os
import time
from typing import Optional
from datetime import datetime
from contextlib import asynccontextmanager

import joblib
import yaml
from fastapi import FastAPI, HTTPException, Request, Header
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import numpy as np

# Feature extraction model
class Features(BaseModel):
    """Features for failure prediction (exactly 10 features matching training)."""
    tokens_total: int = Field(..., ge=0, description="Total tokens used")
    tokens_growth: float = Field(..., ge=0, description="Token growth rate")
    coder_attempts: int = Field(..., ge=0, description="Number of coder attempts")
    repeated_code: int = Field(0, ge=0, description="Count of repeated code outputs")
    tests_failed: int = Field(0, ge=0, description="Number of failed tests")
    tests_passed: int = Field(0, ge=0, description="Number of passed tests")
    distinct_errors: int = Field(0, ge=0, description="Count of distinct error types")
    timeouts: int = Field(0, ge=0, description="Number of timeout errors")
    syntax_errors: int = Field(0, ge=0, description="Number of syntax errors")
    last_code_length: int = Field(0, ge=0, description="Character count of last code output")

class Prediction(BaseModel):
    """Prediction response model."""
    risk: float = Field(..., ge=0, le=1)
    should_stop: bool
    confidence: float
    token_savings: float
    timestamp: str
    model_version: str

# API Key management - disabled for development/internal use
# Set AGENTWATCH_API_KEY_REQUIRED=true in production
VALID_API_KEYS = set(os.getenv("AGENTWATCH_API_KEYS", "").split(",")) if os.getenv("AGENTWATCH_API_KEYS") else set()
API_KEY_REQUIRED = bool(os.getenv("AGENTWATCH_API_KEY_REQUIRED", "false").lower() == "true")

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load model and config on startup."""
    app.state.model = None
    app.state.config = None
    app.state.start_time = time.time()

    try:
        model_path = os.getenv("MODEL_PATH", "models/model.joblib")
        config_path = os.getenv("CONFIG_PATH", "config.yaml")

        if os.path.exists(model_path):
            loaded = joblib.load(model_path)
            # Model may be a dict with 'model' key or the model directly
            if isinstance(loaded, dict) and 'model' in loaded:
                app.state.model = loaded['model']
                app.state.model_metadata = loaded
            else:
                app.state.model = loaded
                app.state.model_metadata = None

        if os.path.exists(config_path):
            with open(config_path) as f:
                app.state.config = yaml.safe_load(f)
    except Exception as e:
        print(f"Warning: Failed to load model or config: {e}")

    yield

app = FastAPI(
    title="AgentWatch API",
    version="1.0.0",
    description="Early failure prediction for multi-agent LLM workflows",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Metrics
REQUEST_COUNT = 0
REQUEST_TIMES = []

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler."""
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": str(exc)}
    )

def extract_features(f: Features) -> np.ndarray:
    """Extract feature vector from Features model (10 features)."""
    return np.array([
        f.tokens_total,
        f.tokens_growth,
        f.coder_attempts,
        f.repeated_code,
        f.tests_failed,
        f.tests_passed,
        f.distinct_errors,
        f.timeouts,
        f.syntax_errors,
        f.last_code_length,
    ])

def validate_api_key(x_api_key: Optional[str] = Header(None)):
    """Validate API key from header."""
    if API_KEY_REQUIRED and (not x_api_key or x_api_key not in VALID_API_KEYS):
        raise HTTPException(status_code=401, detail="Invalid or missing API key")

@app.post("/predict", response_model=Prediction)
async def predict(features: Features, request: Request, x_api_key: Optional[str] = Header(None)):
    """Predict failure risk for a run.

    Args:
        features: Feature vector for the run
        x_api_key: API key for authentication (if required)

    Returns:
        Prediction with risk score and recommendation
    """
    global REQUEST_COUNT, REQUEST_TIMES

    start = time.time()

    # Validate API key
    if API_KEY_REQUIRED:
        validate_api_key(x_api_key)

    # Check model loaded
    if not app.state.model:
        raise HTTPException(status_code=503, detail="Model not loaded")

    # Get threshold from config or default
    threshold = 0.7
    if app.state.config:
        threshold = app.state.config.get("risk_threshold", 0.7)

    # Extract and predict
    X = extract_features(features).reshape(1, -1)
    prob = app.state.model.predict_proba(X)[0]
    risk = float(prob[1]) if len(prob) > 1 else float(prob[0])

    # Calculate token savings (based on checkpoint_k)
    checkpoint_k = 4
    if app.state.config:
        checkpoint_k = app.state.config.get("checkpoint_k", 4)
    token_savings = round(50.0 * (1 - (checkpoint_k / 4)), 2) if checkpoint_k < 4 else 0.0

    # Record metrics
    elapsed = time.time() - start
    REQUEST_COUNT += 1
    REQUEST_TIMES.append(elapsed)

    return Prediction(
        risk=round(risk, 4),
        should_stop=risk > threshold,
        confidence=round(1 - abs(risk - threshold), 4),
        token_savings=0.0 if checkpoint_k >= 4 else 50.0 * (1 - checkpoint_k / 4),
        timestamp=datetime.utcnow().isoformat(),
        model_version="v1.0.0"
    )

@app.post("/predict/batch")
async def predict_batch(features_list: list[Features], request: Request):
    """Batch prediction for multiple runs.

    Args:
        features_list: List of feature vectors

    Returns:
        List of predictions
    """
    if not app.state.model:
        raise HTTPException(status_code=503, detail="Model not loaded")

    threshold = app.state.config.get("risk_threshold", 0.7) if app.state.config else 0.7
    checkpoint_k = app.state.config.get("checkpoint_k", 4) if app.state.config else 4

    results = []
    for f in features_list:
        X = extract_features(f).reshape(1, -1)
        prob = app.state.model.predict_proba(X)[0]
        risk = float(prob[1]) if len(prob) > 1 else float(prob[0])
        results.append({
            "risk": round(risk, 4),
            "should_stop": risk > threshold,
            "token_savings": 0.0 if checkpoint_k >= 4 else 50.0 * (1 - checkpoint_k / 4)
        })

    return {"predictions": results}

@app.get("/health")
async def health():
    """Health check endpoint."""
    health_status = {
        "status": "healthy",
        "model_loaded": app.state.model is not None,
        "uptime_seconds": round(time.time() - app.state.start_time, 2) if app.state.start_time else 0
    }
    if not app.state.model:
        health_status["warnings"] = ["Model not loaded - predictions unavailable"]
    return health_status

@app.get("/metrics")
async def metrics():
    """Prometheus-style metrics endpoint."""
    avg_latency = sum(REQUEST_TIMES) / len(REQUEST_TIMES) if REQUEST_TIMES else 0
    return {
        "agentwatch_request_count_total": REQUEST_COUNT,
        "agentwatch_request_duration_seconds_sum": sum(REQUEST_TIMES),
        "agentwatch_request_duration_seconds_count": len(REQUEST_TIMES),
        "agentwatch_request_duration_seconds_avg": avg_latency,
        "agentwatch_uptime_seconds": time.time() - app.state.start_time
    }

@app.get("/config")
async def get_config():
    """Get current configuration."""
    if not app.state.config:
        raise HTTPException(status_code=503, detail="Config not loaded")
    return app.state.config

@app.get("/")
async def root():
    """Root endpoint with API info."""
    return {
        "name": "AgentWatch",
        "version": "1.0.0",
        "description": "Early failure prediction for multi-agent LLM workflows",
        "endpoints": {
            "POST /predict": "Single prediction",
            "POST /predict/batch": "Batch predictions",
            "GET /health": "Health check",
            "GET /metrics": "Prometheus metrics",
            "GET /config": "Current configuration",
            "GET /docs": "OpenAPI documentation"
        }
    }