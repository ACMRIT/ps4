# Backend Setup and Usage Guide

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Backend
**Windows:**
```bash
run_backend.bat
```

**Linux/Mac:**
```bash
bash run_backend.sh
```

Or directly:
```bash
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Access the API
- **Interactive Docs:** http://localhost:8000/docs
- **Alternative Docs:** http://localhost:8000/redoc
- **API Base URL:** http://localhost:8000

## API Endpoints

### 1. Health Check
**GET** `/health`

Quick health check to verify the backend is running.

**Response:**
```json
{
  "status": "ok"
}
```

---

### 2. Sample Recommendations
**GET** `/sample`

Returns sample recommendation data from `data/raw/` for frontend demo without uploads.

**Response:**
```json
{
  "recommendations": [
    {
      "content_id": "1",
      "platform": "Instagram",
      "time_slot": 10,
      "decision": "SCHEDULE",
      "score": 0.92,
      "confidence": 92,
      "reason": [
        "High Instagram activity at hour 10",
        "Creator has strong base engagement (1.11x)",
        "SHORT content performs best on Instagram"
      ]
    }
  ],
  "metrics": {
    "total_recommendations": 5,
    "avg_score": 0.85,
    "scheduled_percent": 80.0,
    "platform_distribution": {
      "Instagram": 60.0,
      "YouTube": 40.0
    },
    "decision_distribution": {
      "SCHEDULE": 80.0,
      "POST_NOW": 20.0
    }
  }
}
```

---

### 3. Make Predictions
**POST** `/predict`

Two modes:

#### Mode A: Manual JSON (Form Data)
Submit a single content item for recommendation.

**Form Parameters:**
- `creator_id` (string, required): Creator ID
- `content_type` (string, required): "SHORT" or "LONG"
- `created_timestamp` (integer, required): Current hour (0-23)
- `time_sensitivity` (string, optional): "High", "Medium", or "Low" (default: "Medium")

**Example Request with curl:**
```bash
curl -X POST http://localhost:8000/predict \
  -F "creator_id=24" \
  -F "content_type=SHORT" \
  -F "created_timestamp=15" \
  -F "time_sensitivity=High"
```

#### Mode B: CSV Upload
Submit multiple content items via CSV files.

**Files Required (all multipart form data):**
- `content_file` (CSV): content.csv
- `creators_file` (CSV): creators.csv
- `historical_engagement_file` (CSV): historical_engagement.csv
- `platform_activity_file` (CSV): platform_activity.csv

**Example Request with curl:**
```bash
curl -X POST http://localhost:8000/predict \
  -F "content_file=@data/raw/content.csv" \
  -F "creators_file=@data/raw/creators.csv" \
  -F "historical_engagement_file=@data/raw/historical_engagement.csv" \
  -F "platform_activity_file=@data/raw/platform_activity.csv"
```

**Response:**
Same as `/sample` - returns recommendations with metrics and reasons.

---

## CSV File Format

### content.csv
```csv
content_id,creator_id,content_type,created_timestamp,time_sensitivity
1,24,LONG,6,Medium
2,43,LONG,22,Medium
3,44,SHORT,19,Medium
```

### creators.csv
```csv
creator_id,base_engagement,cooldown_hours
1,1.11,4
2,0.62,6
```

### historical_engagement.csv
```csv
creator_id,platform,content_type,time_slot,avg_engagement
1,Instagram,SHORT,0,0.476
1,Instagram,SHORT,1,0.469
```

### platform_activity.csv
```csv
platform,time_slot,activity_score
Instagram,0,0.65
Instagram,1,0.72
```

---

## Recommendation Engine Rules

### Scoring Components
Recommendations are scored using:
- **Historical Engagement (50%):** Past performance of creator-platform-content-time combo
- **Platform Activity (40%):** Overall activity on platform at specific time
- **Content-Platform Match (10%):** Genre compatibility score

**Platform Match Scores:**
- SHORT + Instagram: 1.0
- LONG + YouTube: 1.0
- SHORT + YouTube: 0.85
- LONG + Instagram: 0.7

### Decision Logic
- **POST_NOW:** Best posting time is very soon (high time sensitivity + good score)
- **SCHEDULE:** Best posting time is later (schedule for optimal time)

### Confidence
Confidence (0-100) represents how strong the recommendation is based on score.

### Reasons
Human-readable explanations including:
- Platform activity at recommended time
- Creator's base engagement strength
- Content-platform fit
- Time sensitivity considerations

---

## Database (SQLite)

The backend automatically creates `recommendations.db` to track requests:

**Schema:**
```sql
CREATE TABLE requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    request_type TEXT,
    input_data TEXT,
    output_data TEXT,
    metrics TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

View logs with:
```bash
python
import sqlite3
conn = sqlite3.connect('recommendations.db')
cursor = conn.cursor()
cursor.execute("SELECT * FROM requests LIMIT 10;")
print(cursor.fetchall())
```

---

## Frontend Integration

The backend is CORS-enabled for any frontend origin. To restrict to specific frontend URL, edit `main.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## Testing

### Test with Interactive Docs
1. Go to http://localhost:8000/docs
2. Try each endpoint with the built-in UI
3. Copy curl commands for integration testing

### Test with curl

**Health:**
```bash
curl http://localhost:8000/health
```

**Sample:**
```bash
curl http://localhost:8000/sample
```

**Predict (Manual):**
```bash
curl -X POST http://localhost:8000/predict \
  -F "creator_id=24" \
  -F "content_type=SHORT" \
  -F "created_timestamp=15"
```

---

## Troubleshooting

### Port Already in Use
If port 8000 is in use, run on different port:
```bash
python -m uvicorn main:app --port 8001
```

### Data Directory Not Found
Ensure `data/raw/` exists with:
- content.csv
- creators.csv
- historical_engagement.csv
- platform_activity.csv

### Module Not Found
Reinstall dependencies:
```bash
pip install --upgrade -r requirements.txt
```

### CORS Issues
Check that the frontend is making requests to `http://localhost:8000` (or appropriate backend URL).

---

## Production Deployment

For production:

1. **Install production server:**
   ```bash
   pip install gunicorn
   ```

2. **Run with Gunicorn:**
   ```bash
   gunicorn -w 4 -b 0.0.0.0:8000 main:app
   ```

3. **Update CORS origins** to your frontend domain

4. **Use environment variables** for sensitive config

5. **Enable HTTPS** with reverse proxy (nginx/Apache)

---

## Architecture

```
main.py              - FastAPI app, endpoints, CORS setup
engine.py            - Core recommendation logic, scoring, metrics
requirements.txt     - Python dependencies
recommendations.db   - SQLite database (auto-created)
data/raw/           - Training/demo data
```

**Data Flow:**
1. Frontend sends request → main.py
2. main.py validates and routes to engine.py
3. engine.py loads CSVs, scores candidates, generates reasons
4. Results returned with metrics
5. Optional: Save to SQLite for tracking

---

## Performance

- Single prediction: ~100-200ms
- Batch (50 items): ~500-1000ms
- Memory usage: ~50MB base + data
- No external dependencies (local CSV processing)

---

## Notes

- All scoring is deterministic (same input = same output)
- No randomization in recommendation logic
- Frontend can cache results reliably
- Suitable for both real-time and batch processing
