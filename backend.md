# FastAPI Backend Build Plan for Creator Content Posting Optimization System

## Goal
Build a clean FastAPI backend that wraps the deterministic recommendation engine and serves results to the React frontend through REST APIs.

## Tech Stack
- FastAPI
- Uvicorn
- Pydantic
- Python CSV handling
- CORS enabled for frontend integration

## Responsibilities
The backend must:
1. Expose a health endpoint
2. Return sample recommendation data
3. Accept manual recommendation requests
4. Accept CSV uploads for bulk recommendation generation
5. Return deterministic recommendation results and metrics
6. Reuse the same scoring logic used by the CLI recommender

## Suggested Folder Structure
```text
backend/
  main.py
  recommend.py
  requirements.txt
  data/
    raw/
      content.csv
      creators.csv
      historical_engagement.csv
      platform_activity.csv
```

## API Contract

### 1. GET /health
Response:
```json
{ "status": "ok" }
```

### 2. GET /sample
Return a sample recommendation payload so the frontend can show a demo without uploads.

Response shape:
```json
{
  "recommendations": [
    {
      "content_id": 1,
      "platform": "Instagram",
      "time_slot": 20,
      "decision": "SCHEDULE",
      "score": 1.12,
      "confidence": 91,
      "reason": [
        "High Instagram activity",
        "Creator performs well on Instagram",
        "SHORT content boost"
      ]
    }
  ],
  "metrics": {
    "total_recommendations": 1,
    "avg_score": 1.12,
    "scheduled_percent": 82,
    "platform_distribution": {
      "Instagram": 70,
      "YouTube": 30
    }
  }
}
```

### 3. POST /predict
Support two modes:
- manual JSON input
- CSV upload mode

#### Manual JSON input
Example:
```json
{
  "creator_id": 12,
  "content_type": "SHORT",
  "created_timestamp": 15,
  "time_sensitivity": "Medium"
}
```

#### CSV upload mode
Accept multipart form-data with these files:
- content.csv
- creators.csv
- historical_engagement.csv
- platform_activity.csv

## Recommendation Engine Rules
Use deterministic scoring and no randomness.

### Candidate evaluation
For each content item, evaluate every:
- platform: Instagram, YouTube
- time_slot: 0–23

### Scoring
Use a score composed of:
- platform activity score
- historical engagement score
- content-platform match score

Suggested weight split:
- activity_score: 0.4
- historical_engagement: 0.5
- content_platform_match: 0.1

### Platform match rules
- SHORT + Instagram => 1.0
- LONG + YouTube => 1.0
- SHORT + YouTube => 0.85
- LONG + Instagram => 0.7

### Fallback hierarchy
When direct historical data is missing:
1. creator-platform-content-time
2. creator-platform average
3. platform-content average
4. global average

### Tie-breaking
1. Higher score
2. Earlier time slot
3. Alphabetical platform name

### Decision logic
If the best time is within 2 hours of the current time:
- `POST_NOW`
Otherwise:
- `SCHEDULE`

## Response Format
Return JSON shaped like this:
```json
{
  "recommendations": [
    {
      "content_id": 1,
      "platform": "Instagram",
      "time_slot": 20,
      "decision": "SCHEDULE",
      "score": 1.12,
      "confidence": 91,
      "reason": ["High Instagram activity"]
    }
  ],
  "metrics": {
    "total_recommendations": 1,
    "avg_score": 1.12,
    "scheduled_percent": 82,
    "platform_distribution": {
      "Instagram": 70,
      "YouTube": 30
    }
  }
}
```

## Implementation Order
1. Create `main.py` with FastAPI app and CORS middleware
2. Create `recommend.py` with reusable deterministic scoring functions
3. Add Pydantic request models
4. Add CSV upload parsing
5. Add `/sample` demo response
6. Add metrics calculation
7. Test both JSON and CSV request flows
8. Wire in frontend-friendly response structure

## Backend Design Notes
- Keep the backend modular so the scoring logic can be reused by CLI and API
- Return all fields the frontend needs for cards, charts, and tables
- Prefer stable, deterministic outputs so the UI always shows the same result for the same input
- Keep error messages clear for missing files or invalid content types

## Definition of Done
- Backend starts with Uvicorn
- `/health` returns `ok`
- `/sample` returns valid demo data
- `/predict` works for manual JSON input
- `/predict` works for CSV upload mode
- Output format matches the frontend contract
- CORS works with the React app

## Notes for the Team
This backend should be the single source of truth for recommendation logic. The React frontend should only send requests and display the returned recommendations, metrics, and reasons.
