# Frontend Build Plan for Creator Content Posting Optimization System

## Goal
Build a polished React frontend that lets judges or users upload CSV files or use manual input, then view deterministic recommendations, confidence, and charts from the FastAPI backend.

## Tech Stack
- React + Vite
- Tailwind CSS
- Axios
- Chart.js
- Responsive, modern dashboard UI

## What the Frontend Must Show
1. Hero section with project title and subtitle
2. Manual recommendation form
3. CSV upload section
4. Bulk recommendations results table
5. Metrics cards
6. Chart visualizations
7. Loading, success, and error states

## Pages / Sections

### 1. App Shell
- Navbar with project name
- Optional sidebar for navigation anchors:
  - Home
  - Manual Prediction
  - CSV Upload
  - Results
  - Charts

### 2. Hero Section
- Title: Creator Content Posting Optimization System
- Subtitle: Optimize posting time and platform for maximum engagement.
- Buttons:
  - Use Sample Data
  - Upload CSVs
- Clean dark/light modern look with rounded cards and soft gradients

### 3. Manual Recommendation Form
Fields:
- Creator ID
- Content Type dropdown: SHORT / LONG
- Current Hour (0–23)
- Optional time sensitivity dropdown: Low / Medium / High

Button:
- Get Recommendation

Result card should show:
- Platform
- Time slot
- Decision
- Score
- Confidence
- Reason list

### 4. CSV Upload Section
Allow uploading these files:
- content.csv
- creators.csv
- historical_engagement.csv
- platform_activity.csv

Button:
- Generate Bulk Recommendations

The UI should show:
- selected filenames
- upload validation
- loading spinner while request runs
- clear error messages if a file is missing

### 5. Results Table
Columns:
- Content ID
- Platform
- Time Slot
- Decision
- Score
- Confidence

Add:
- search by content ID
- pagination if time allows
- row highlight on hover

### 6. Metrics Cards
Show these summary metrics:
- Total recommendations
- Average score
- Scheduled %
- Instagram vs YouTube %

### 7. Charts
Use Chart.js for:
- Platform Distribution Pie Chart
- Recommended Time Slot Bar Chart
- Schedule vs Post Now Doughnut Chart

Charts must update whenever new API data is returned.

## Component Breakdown
- `Navbar`
- `HeroSection`
- `ManualForm`
- `UploadPanel`
- `ResultCard`
- `MetricsCards`
- `ResultsTable`
- `ChartsPanel`
- `LoadingSpinner`
- `ErrorBanner`

## Suggested Folder Structure
```text
src/
  components/
    Navbar.jsx
    HeroSection.jsx
    ManualForm.jsx
    UploadPanel.jsx
    ResultCard.jsx
    MetricsCards.jsx
    ResultsTable.jsx
    ChartsPanel.jsx
    LoadingSpinner.jsx
    ErrorBanner.jsx
  pages/
    Dashboard.jsx
  services/
    api.js
  utils/
    formatters.js
  App.jsx
  main.jsx
```

## API Contract the Frontend Should Expect

### GET /health
Response:
```json
{ "status": "ok" }
```

### GET /sample
Response:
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
      "reason": ["High Instagram activity", "Creator performs well on Instagram", "SHORT content boost"]
    }
  ],
  "metrics": {
    "avg_score": 1.02,
    "scheduled_percent": 82,
    "platform_distribution": {
      "Instagram": 70,
      "YouTube": 30
    }
  }
}
```

### POST /predict
Frontend should support two modes:
1. Manual JSON input
2. CSV upload form-data

Manual example:
```json
{
  "creator_id": 12,
  "content_type": "SHORT",
  "created_timestamp": 15
}
```

CSV upload fields:
- content.csv
- creators.csv
- historical_engagement.csv
- platform_activity.csv

Expected response shape:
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

## Frontend State Management
Keep it simple:
- local component state for forms
- one shared dashboard state for response data
- loading and error states from API calls

## UX Requirements
- Mobile responsive
- Rounded cards
- Hover effects
- Clear spacing
- Modern dashboard styling
- Easy-to-read results table
- Confidence badges
- Reason chips
- Smooth transitions for result updates

## Implementation Order
1. Set up Vite + React + Tailwind
2. Build app shell and hero section
3. Add manual form
4. Add upload panel
5. Connect Axios service to backend
6. Render results table and cards
7. Add Chart.js charts
8. Polish loading/error states

## What Not to Build Yet
- Authentication
- Complex routing
- Search across the whole dataset
- Advanced filters
- Admin panels

## Definition of Done
- UI runs locally
- Manual form calls backend successfully
- CSV upload calls backend successfully
- Results table renders API data
- Charts update from API response
- App looks polished enough for judges

## Notes for Your Friend
Keep the UI simple but clean. The judges should be able to understand the flow in under 30 seconds:
Upload or enter data -> get recommendation -> see metrics and charts.
