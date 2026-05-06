from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.recommendation_engine import get_best_recommendation
import pandas as pd
import random

app = FastAPI()
# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ======================================
# HOME ROUTE
# ======================================

@app.get("/")
def home():

    return {
        "message": "PostPilot AI Backend Running"
    }

# ======================================
# RECOMMENDATION API
# ======================================

@app.get("/recommend")
def recommend(
    creator_id: int,
    content_type: str,
    created_timestamp: int,
    time_sensitivity: str
):

    result = get_best_recommendation(
        creator_id=creator_id,
        content_type=content_type,
        created_timestamp=created_timestamp,
        time_sensitivity=time_sensitivity
    )

    return result

# ======================================
# ANALYTICS API
# ======================================

@app.get("/analytics")
def analytics():

    content_df = pd.read_csv("data/raw/content.csv")

    total_posts = len(content_df)

    high_sensitivity_posts = len(
        content_df[
            content_df["time_sensitivity"] == "High"
        ]
    )

    short_posts = len(
        content_df[
            content_df["content_type"] == "SHORT"
        ]
    )

    long_posts = len(
        content_df[
            content_df["content_type"] == "LONG"
        ]
    )

    return {

        "total_posts": total_posts,

        "high_sensitivity_posts":
        high_sensitivity_posts,

        "short_posts":
        short_posts,

        "long_posts":
        long_posts
    }

# ======================================
# CONTENT PIPELINE API
# ======================================

@app.get("/content-pipeline")
def content_pipeline():

    content_df = pd.read_csv("data/raw/content.csv")

    pipeline = []

    # First 15 rows
    sample_data = content_df.head(15)

    for _, row in sample_data.iterrows():

        creator_id = int(row["creator_id"])
        content_type = row["content_type"]
        created_timestamp = int(row["created_timestamp"])

        # Convert dataset values
        sensitivity_map = {
            "High": "HIGH",
            "Medium": "MEDIUM",
            "Low": "LOW"
        }

        time_sensitivity = sensitivity_map[
            row["time_sensitivity"]
        ]

        # Recommendation engine
        recommendation = get_best_recommendation(
            creator_id=creator_id,
            content_type=content_type,
            created_timestamp=created_timestamp,
            time_sensitivity=time_sensitivity
        )

        pipeline.append({

            "content_id":
            int(row["content_id"]),

            "creator_id":
            creator_id,

            "content_type":
            content_type,

            "time_sensitivity":
            time_sensitivity,

            "recommended_platform":
            recommendation["recommended_platform"],

            "recommended_time":
            recommendation["recommended_time"],

            "action":
            recommendation["action"],

            "expected_engagement":
            recommendation["expected_engagement"]
        })

    return pipeline