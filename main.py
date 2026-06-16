import pickle
import numpy as np
import os
import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, validator
from datetime import datetime
from database import (init_db, save_prediction,
                     get_history, get_metrics)
from cache import CacheManager

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Outlet Classifier API",
    description="ML API with Redis Cache + SQLite",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

# Initialize database
init_db()

# Initialize cache
cache = CacheManager(
    host=os.getenv('REDIS_HOST', 'localhost'),
    port=int(os.getenv('REDIS_PORT', 6379))
)

# Load model
try:
    with open('model.pkl', 'rb') as f:
        model = pickle.load(f)
    logger.info("✅ Model loaded!")
except Exception as e:
    logger.error(f"❌ Model load failed: {e}")
    model = None

TIERS = {0: "Low Performer", 1: "High Performer"}

# ─────────────────────────────
# REQUEST MODELS
# ─────────────────────────────

class OutletData(BaseModel):
    outlet_id: str
    features: list[float]

    @validator('features')
    def check_features(cls, v):
        if len(v) != 10:
            raise ValueError(
                f'Need 10 features, got {len(v)}'
            )
        return v

    class Config:
        schema_extra = {
            "example": {
                "outlet_id": "OUT001",
                "features": [
                    1.2, 0.5, -0.3, 2.1, 0.8,
                    -1.2, 0.4, 1.1, -0.7, 0.9
                ]
            }
        }

class BatchRequest(BaseModel):
    outlets: list[OutletData]

# ─────────────────────────────
# HELPER
# ─────────────────────────────

def run_prediction(outlet_id, features):
    if model is None:
        raise HTTPException(
            status_code=503,
            detail="Model not available"
        )

    # Check cache first
    cache_key = f"pred:{outlet_id}"
    cached = cache.get(cache_key)

    if cached:
        logger.info(f"⚡ Cache HIT: {outlet_id}")
        cached['from_cache'] = True
        save_prediction(
            outlet_id,
            cached['prediction'],
            cached['performance_tier'],
            cached['confidence'],
            from_cache=True
        )
        return cached

    # Fresh prediction
    logger.info(f"🔄 Predicting: {outlet_id}")
    X = np.array(features).reshape(1, -1)
    prediction = int(model.predict(X)[0])
    confidence = round(
        float(model.predict_proba(X)[0].max()), 3
    )

    result = {
        "outlet_id": outlet_id,
        "prediction": prediction,
        "performance_tier": TIERS[prediction],
        "confidence": confidence,
        "from_cache": False,
        "timestamp": datetime.now().isoformat()
    }

    # Save to cache and database
    cache.set(cache_key, result, expire=3600)
    save_prediction(
        outlet_id, prediction,
        TIERS[prediction], confidence,
        from_cache=False
    )

    return result

# ─────────────────────────────
# ENDPOINTS
# ─────────────────────────────

@app.get("/", tags=["General"])
def root():
    return {
        "message": "Outlet Classifier API v2.0",
        "docs": "/docs",
        "health": "/health"
    }

@app.get("/health", tags=["General"])
def health():
    return {
        "status": "healthy",
        "model": "loaded" if model else "error",
        "cache": cache.get_stats(),
        "timestamp": datetime.now().isoformat()
    }

@app.post("/predict", tags=["Predictions"])
def predict(data: OutletData):
    """
    Predict outlet performance.
    First call: ML model runs, result cached.
    Repeat call: Returns from cache instantly!
    """
    return run_prediction(
        data.outlet_id,
        data.features
    )

@app.post("/predict/batch", tags=["Predictions"])
def predict_batch(data: BatchRequest):
    """Predict for multiple outlets at once"""
    results = []
    for outlet in data.outlets:
        result = run_prediction(
            outlet.outlet_id,
            outlet.features
        )
        results.append(result)
    return {
        "predictions": results,
        "total": len(results),
        "timestamp": datetime.now().isoformat()
    }

@app.get("/history", tags=["Analytics"])
def prediction_history(limit: int = 10):
    """Get recent predictions from SQLite"""
    return {
        "history": get_history(limit),
        "count": limit
    }

@app.get("/metrics", tags=["Analytics"])
def model_metrics():
    """Get model performance metrics"""
    return {
        "metrics": get_metrics(),
        "model_version": "1.0.0"
    }

@app.delete("/cache/{outlet_id}", tags=["Cache"])
def clear_cache(outlet_id: str):
    """Clear cached prediction for outlet"""
    success = cache.delete(f"pred:{outlet_id}")
    return {
        "message": f"Cache cleared for {outlet_id}",
        "success": success
    }

@app.get("/cache/stats", tags=["Cache"])
def cache_stats():
    """Get Redis statistics"""
    return cache.get_stats()