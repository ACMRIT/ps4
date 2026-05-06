# Backend - Creator Content Posting Optimization API

FastAPI backend for deterministic content recommendation engine.

## Quick Start

### 1. Activate Virtual Environment

**Windows:**
```bash
venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### 2. Start Server

**Windows:**
```bash
run_backend.bat
```

**Linux/Mac:**
```bash
bash run_backend.sh
```

**Or directly:**
```bash
python main.py
```

Server runs on: **http://localhost:8000**

### 3. Access API

- **Interactive Docs:** http://localhost:8000/docs
- **Alternative Docs:** http://localhost:8000/redoc

---

## Structure

```
backend/
├── main.py                      # FastAPI app & endpoints
├── engine.py                    # Recommendation logic & scoring
├── requirements.txt             # Python dependencies
├── recommendations.db           # SQLite database
├── venv/                        # Virtual environment
├── run_backend.bat              # Windows startup script
├── run_backend.sh               # Linux/Mac startup script
├── BACKEND_GUIDE.md             # Complete API documentation
├── BACKEND_SETUP_COMPLETE.md    # Implementation summary
└── README.md                    # This file
```

---

## API Endpoints

### 1. Health Check
```bash
GET /health
```

### 2. Sample Recommendations
```bash
GET /sample
```

### 3. Make Predictions
```bash
POST /predict
```

**Manual mode:**
```bash
curl -X POST http://localhost:8000/predict \
  -F "creator_id=24" \
  -F "content_type=SHORT" \
  -F "created_timestamp=15" \
  -F "time_sensitivity=High"
```

**CSV upload mode:**
```bash
curl -X POST http://localhost:8000/predict \
  -F "content_file=@../sample_input/content.csv" \
  -F "creators_file=@../sample_input/creators.csv" \
  -F "historical_engagement_file=@../sample_input/historical_engagement.csv" \
  -F "platform_activity_file=@../sample_input/platform_activity.csv"
```

---

## File Reference

### main.py
- FastAPI application setup
- CORS middleware configuration  
- HTTP endpoints (/health, /sample, /predict)
- Request validation (Pydantic models)
- Response formatting

### engine.py
- CSV parsing functions
- Recommendation scoring algorithm
- Metric calculations
- SQLite database operations
- Historical data fallback logic

### requirements.txt
- FastAPI 0.104.1
- Uvicorn 0.24.0 (ASGI server)
- Pydantic 2.5.0 (data validation)
- python-multipart (file upload support)

### venv/
- Python 3.13 virtual environment
- All dependencies installed
- Isolated from system Python

---

## Data Paths

Backend code references data relative to project root:
- `../data/raw/content.csv`
- `../data/raw/creators.csv`
- `../data/raw/historical_engagement.csv`
- `../data/raw/platform_activity.csv`

Ensure these files exist in the `data/raw/` directory before running.

---

## Recommendation Engine

### Scoring Components
- **Historical Engagement (50%)** - Past performance data
- **Platform Activity (40%)** - Time-slot activity  
- **Content-Platform Match (10%)** - Genre compatibility

### Decisions
- **POST_NOW:** Optimal time is immediate
- **SCHEDULE:** Optimal time is later

### Confidence
0-100 score based on recommendation strength.

### Reasons
Human-readable explanations for each recommendation.

---

## Database

SQLite database at `recommendations.db` tracks:
- Request type (manual or CSV)
- Input data
- Output recommendations
- Metrics
- Timestamp

---

## Troubleshooting

**Port 8000 in use?**
```bash
python main.py --port 8001
```

**Modules not found?**
```bash
pip install -r requirements.txt
```

**Data directory not found?**
Verify `../data/raw/` contains all required CSV files.

---

## Documentation

- **BACKEND_GUIDE.md** - Detailed API documentation & examples
- **BACKEND_SETUP_COMPLETE.md** - Implementation summary & testing results

---

## Next Steps

1. Start the server
2. Test endpoints at http://localhost:8000/docs
3. Connect frontend to http://localhost:8000
4. Use `/sample` for demo mode
5. Use `/predict` for recommendations

---

Backend is production-ready! 🚀
