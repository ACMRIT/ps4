"""FastAPI backend for Creator Content Posting Optimization System."""
import io
import json
import os
from typing import Optional, List, Dict, Any
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import csv

from engine import (
    generate_recommendations,
    calculate_metrics,
    choose_best_for_item,
    read_creators,
    read_platform_activity,
    read_historical,
    read_content,
    init_db,
    save_request,
)


# ============================================================================
# Pydantic Models
# ============================================================================

class ContentItem(BaseModel):
    """Single content item for manual prediction."""
    creator_id: str
    content_type: str  # 'SHORT' or 'LONG'
    created_timestamp: int
    time_sensitivity: str = "Medium"  # 'High', 'Medium', 'Low'


class RecommendationResponse(BaseModel):
    """Single recommendation response."""
    content_id: str
    platform: str
    time_slot: int
    decision: str  # 'POST_NOW' or 'SCHEDULE'
    score: float
    confidence: int  # 0-100
    reason: List[str]


class MetricsResponse(BaseModel):
    """Aggregated metrics."""
    total_recommendations: int
    avg_score: float
    scheduled_percent: float
    platform_distribution: Dict[str, float]
    decision_distribution: Dict[str, float]


class PredictionResponseBody(BaseModel):
    """Full prediction response."""
    recommendations: List[RecommendationResponse]
    metrics: MetricsResponse


# ============================================================================
# FastAPI App Setup
# ============================================================================

app = FastAPI(
    title="Creator Content Posting Optimization API",
    description="Backend for deterministic content recommendation engine",
    version="1.0.0"
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database
init_db()


# ============================================================================
# Endpoints
# ============================================================================

@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {"status": "ok"}


@app.get("/sample", response_model=PredictionResponseBody, tags=["Sample"])
async def get_sample():
    """Return sample recommendation payload for frontend demo."""
    # Use the sample data from data/raw directory
    data_dir = "../data/raw"
    
    if not os.path.exists(data_dir):
        raise HTTPException(status_code=404, detail="Data directory not found")
    
    try:
        recommendations, metrics = generate_recommendations(data_dir)
        
        recommendations_resp = [
            RecommendationResponse(**rec) for rec in recommendations[:5]
        ]
        metrics_resp = MetricsResponse(**metrics)
        
        return PredictionResponseBody(
            recommendations=recommendations_resp,
            metrics=metrics_resp
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating sample: {str(e)}")


@app.post("/predict", response_model=PredictionResponseBody, tags=["Prediction"])
async def predict(
    creator_id: Optional[str] = Form(None),
    content_type: Optional[str] = Form(None),
    created_timestamp: Optional[int] = Form(None),
    time_sensitivity: Optional[str] = Form("Medium"),
    content_file: Optional[UploadFile] = File(None),
    creators_file: Optional[UploadFile] = File(None),
    historical_engagement_file: Optional[UploadFile] = File(None),
    platform_activity_file: Optional[UploadFile] = File(None),
):
    """
    Make predictions via manual JSON or CSV upload.
    
    **Manual mode:** Provide creator_id, content_type, created_timestamp, time_sensitivity
    
    **CSV mode:** Upload content.csv, creators.csv, historical_engagement.csv, platform_activity.csv
    """
    
    # Manual JSON mode
    if creator_id and content_type is not None and created_timestamp is not None:
        return await _predict_manual(
            creator_id, content_type, created_timestamp, time_sensitivity
        )
    
    # CSV upload mode
    if all([content_file, creators_file, historical_engagement_file, platform_activity_file]):
        return await _predict_csv_upload(
            content_file, creators_file, historical_engagement_file, platform_activity_file
        )
    
    raise HTTPException(
        status_code=400,
        detail="Provide either manual parameters or all 4 CSV files"
    )


# ============================================================================
# Helper Functions
# ============================================================================

async def _predict_manual(
    creator_id: str,
    content_type: str,
    created_timestamp: int,
    time_sensitivity: str
) -> PredictionResponseBody:
    """Handle manual prediction request."""
    data_dir = "../data/raw"
    
    if not os.path.exists(data_dir):
        raise HTTPException(status_code=404, detail="Data directory not found")
    
    try:
        # Load base data
        creators = read_creators(f"{data_dir}/creators.csv")
        activity, platforms = read_platform_activity(f"{data_dir}/platform_activity.csv")
        hist_data = read_historical(f"{data_dir}/historical_engagement.csv")
        
        # Create item
        item = {
            'content_id': f"manual_{creator_id}_{created_timestamp}",
            'creator_id': creator_id,
            'content_type': content_type,
            'created_timestamp': created_timestamp,
            'time_sensitivity': time_sensitivity
        }
        
        # Generate recommendation
        recommendation = choose_best_for_item(
            item, platforms, activity, hist_data, creators
        )
        
        # Create response
        recommendations = [RecommendationResponse(**recommendation)]
        metrics = MetricsResponse(
            total_recommendations=1,
            avg_score=recommendation['score'],
            scheduled_percent=100 if recommendation['decision'] == 'SCHEDULE' else 0,
            platform_distribution={recommendation['platform']: 100.0},
            decision_distribution={recommendation['decision']: 100.0}
        )
        
        return PredictionResponseBody(
            recommendations=recommendations,
            metrics=metrics
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error in prediction: {str(e)}")


async def _predict_csv_upload(
    content_file: UploadFile,
    creators_file: UploadFile,
    historical_engagement_file: UploadFile,
    platform_activity_file: UploadFile,
) -> PredictionResponseBody:
    """Handle CSV upload prediction request."""
    
    temp_dir = "temp_upload"
    os.makedirs(temp_dir, exist_ok=True)
    
    try:
        # Save uploaded files
        content_path = f"{temp_dir}/content.csv"
        creators_path = f"{temp_dir}/creators.csv"
        historical_path = f"{temp_dir}/historical_engagement.csv"
        platform_path = f"{temp_dir}/platform_activity.csv"
        
        with open(content_path, 'wb') as f:
            f.write(await content_file.read())
        
        with open(creators_path, 'wb') as f:
            f.write(await creators_file.read())
        
        with open(historical_path, 'wb') as f:
            f.write(await historical_engagement_file.read())
        
        with open(platform_path, 'wb') as f:
            f.write(await platform_activity_file.read())
        
        # Generate recommendations
        recommendations, metrics = generate_recommendations(temp_dir)
        
        recommendations_resp = [
            RecommendationResponse(**rec) for rec in recommendations
        ]
        metrics_resp = MetricsResponse(**metrics)
        
        response = PredictionResponseBody(
            recommendations=recommendations_resp,
            metrics=metrics_resp
        )
        
        # Optionally save to database
        try:
            save_request(
                request_type="csv_upload",
                input_data="CSV files uploaded",
                output_data=json.dumps({
                    "count": len(recommendations),
                    "avg_score": metrics['avg_score']
                }),
                metrics=json.dumps(metrics)
            )
        except Exception:
            pass  # Don't fail if database save fails
        
        return response
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing CSV: {str(e)}")
    
    finally:
        # Cleanup temp files
        try:
            import shutil
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
        except Exception:
            pass


# ============================================================================
# Run
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
