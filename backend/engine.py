"""Enhanced deterministic recommendation engine for the ACM event project."""
import csv
import sqlite3
from collections import defaultdict
from typing import Dict, List, Tuple, Any


def _clean_row(row):
    """Normalize header keys (strip BOM, quotes, whitespace)."""
    return {
        (k or '').strip().lstrip('\ufeff').strip('"').strip(): v 
        for k, v in row.items()
    }


def read_creators(path: str) -> Dict[str, Dict[str, Any]]:
    """Read creators CSV and return creator metadata."""
    creators = {}
    with open(path, newline='', encoding='utf-8-sig') as f:
        r = csv.DictReader(f)
        for raw in r:
            row = _clean_row(raw)
            cid = row.get('creator_id')
            if cid is None:
                continue
            try:
                base = float(row.get('base_engagement', '') or 1.0)
            except ValueError:
                base = 1.0
            try:
                cooldown = int(row.get('cooldown_hours', '') or 0)
            except ValueError:
                cooldown = 0
            creators[cid] = {'base': base, 'cooldown': cooldown}
    return creators


def read_platform_activity(path: str) -> Tuple[Dict, List[str]]:
    """Read platform activity and return activity scores and platform list."""
    activity = defaultdict(dict)
    platforms = set()
    with open(path, newline='', encoding='utf-8-sig') as f:
        r = csv.DictReader(f)
        for raw in r:
            row = _clean_row(raw)
            p = row.get('platform')
            if p is None:
                continue
            t = int(row.get('time_slot', 0))
            s = float(row.get('activity_score', 0.6))
            activity[p][t] = s
            platforms.add(p)
    return dict(activity), sorted(platforms)


def read_historical(path: str) -> Tuple[Dict, Dict, Dict, float]:
    """Read historical engagement and compute fallback aggregates."""
    hist = {}
    creator_platform_vals = defaultdict(list)
    platform_content_vals = defaultdict(list)
    global_vals = []
    
    with open(path, newline='', encoding='utf-8-sig') as f:
        r = csv.DictReader(f)
        for raw in r:
            row = _clean_row(raw)
            try:
                key = (row['creator_id'], row['platform'], row['content_type'], int(row.get('time_slot', 0)))
            except Exception:
                continue
            try:
                val = float(row.get('avg_engagement', '') or 0.0)
            except ValueError:
                val = 0.0
            hist[key] = val
            creator_platform_vals[(row['creator_id'], row['platform'])].append(val)
            platform_content_vals[(row['platform'], row['content_type'])].append(val)
            global_vals.append(val)

    def avg(lst):
        return sum(lst) / len(lst) if lst else 0.0

    creator_platform_avg = {k: avg(v) for k, v in creator_platform_vals.items()}
    platform_content_avg = {k: avg(v) for k, v in platform_content_vals.items()}
    global_avg = avg(global_vals)
    return hist, creator_platform_avg, platform_content_avg, global_avg


def read_content(path: str) -> List[Dict[str, Any]]:
    """Read content CSV and return list of content items."""
    items = []
    with open(path, newline='', encoding='utf-8-sig') as f:
        r = csv.DictReader(f)
        for raw in r:
            row = _clean_row(raw)
            try:
                created_ts = int(row.get('created_timestamp', 0))
            except ValueError:
                created_ts = 0
            items.append({
                'content_id': row.get('content_id'),
                'creator_id': row.get('creator_id'),
                'content_type': row.get('content_type'),
                'created_timestamp': created_ts,
                'time_sensitivity': row.get('time_sensitivity', 'Medium')
            })
    return items


WAIT_THRESH = {'High': 0.95, 'Medium': 0.85, 'Low': 0.7}

# Platform match scores (content type + platform compatibility)
PLATFORM_MATCH_SCORES = {
    ('SHORT', 'Instagram'): 1.0,
    ('LONG', 'YouTube'): 1.0,
    ('SHORT', 'YouTube'): 0.85,
    ('LONG', 'Instagram'): 0.7,
}


def get_platform_match_score(content_type: str, platform: str) -> float:
    """Get platform match score for content type."""
    return PLATFORM_MATCH_SCORES.get((content_type, platform), 0.5)


def choose_best_for_item(
    item: Dict,
    platforms: List[str],
    activity: Dict,
    hist_data: Tuple,
    creators: Dict
) -> Dict[str, Any]:
    """Choose the best platform and time slot for a content item."""
    hist, creator_avgs, platform_content_avgs, global_avg = hist_data
    
    cid = item['creator_id']
    cbase = creators.get(cid, {}).get('base', 1.0)
    created = item['created_timestamp']
    sens = item['time_sensitivity']
    threshold = WAIT_THRESH.get(sens, 0.85)

    candidates = []
    for p in platforms:
        for t in range(24):
            # Lookup historical engagement with fallbacks
            hkey = (cid, p, item['content_type'], t)
            if hkey in hist:
                hval = hist[hkey]
            else:
                hval = (
                    creator_avgs.get((cid, p)) or 
                    platform_content_avgs.get((p, item['content_type'])) or 
                    global_avg
                )

            activity_score = activity.get(p, {}).get(t, 0.6)
            platform_match = get_platform_match_score(item['content_type'], p)
            
            # Combined score: 0.5 * historical + 0.4 * activity + 0.1 * platform_match
            score = (hval * 0.5) + (activity_score * 0.4) + (platform_match * 0.1)
            score *= cbase
            
            candidates.append((score, p, t, hval, activity_score, platform_match))

    # Deterministic ordering: score desc, time asc, platform asc
    candidates_sorted = sorted(candidates, key=lambda x: (-x[0], x[2], x[1]))
    best_all = candidates_sorted[0]

    # Best now (slot == created)
    now_candidates = [c for c in candidates_sorted if c[2] == created]
    now_best = now_candidates[0] if now_candidates else (0.0, platforms[0], created, 0.0, 0.0, 0.0)

    # Best future (slot >= created)
    future_candidates = [c for c in candidates_sorted if c[2] >= created]
    future_best = future_candidates[0] if future_candidates else best_all

    now_score = now_best[0]
    future_score = future_best[0]

    if now_score >= future_score * threshold:
        decision = 'POST_NOW'
        chosen = now_best
    else:
        decision = 'SCHEDULE'
        chosen = future_best

    # Generate reasons
    reasons = _generate_reasons(
        item, chosen, cid, creators, activity, hist_data, PLATFORM_MATCH_SCORES
    )

    # Calculate confidence (0-100)
    confidence = min(100, max(0, int(chosen[0] * 100)))

    return {
        'content_id': item['content_id'],
        'platform': chosen[1],
        'time_slot': chosen[2],
        'decision': decision,
        'score': round(chosen[0], 2),
        'confidence': confidence,
        'reason': reasons
    }


def _generate_reasons(
    item: Dict,
    chosen: Tuple,
    cid: str,
    creators: Dict,
    activity: Dict,
    hist_data: Tuple,
    platform_match_scores: Dict
) -> List[str]:
    """Generate human-readable reasons for the recommendation."""
    reasons = []
    platform = chosen[1]
    time_slot = chosen[2]
    _, _, _, _, _, platform_match = chosen
    
    # Platform activity reason
    activity_score = activity.get(platform, {}).get(time_slot, 0.6)
    if activity_score > 0.7:
        reasons.append(f"High {platform} activity at hour {time_slot}")
    else:
        reasons.append(f"{platform} active at hour {time_slot}")
    
    # Creator performance reason
    base_eng = creators.get(cid, {}).get('base', 1.0)
    if base_eng > 1.0:
        reasons.append(f"Creator has strong base engagement ({base_eng:.2f}x)")
    
    # Content-platform match reason
    match_score = platform_match_scores.get((item['content_type'], platform), 0.5)
    if match_score == 1.0:
        reasons.append(f"{item['content_type']} content performs best on {platform}")
    else:
        reasons.append(f"{item['content_type']} content compatible with {platform}")
    
    # Timing reason
    if item['time_sensitivity'] == 'High':
        reasons.append("High time sensitivity - prioritized quick scheduling")
    
    return reasons


def calculate_metrics(recommendations: List[Dict]) -> Dict[str, Any]:
    """Calculate aggregated metrics from recommendations."""
    if not recommendations:
        return {
            'total_recommendations': 0,
            'avg_score': 0.0,
            'scheduled_percent': 0,
            'platform_distribution': {},
            'decision_distribution': {}
        }
    
    total_score = sum(r['score'] for r in recommendations)
    scheduled = sum(1 for r in recommendations if r['decision'] == 'SCHEDULE')
    
    platform_dist = defaultdict(int)
    decision_dist = defaultdict(int)
    
    for r in recommendations:
        platform_dist[r['platform']] += 1
        decision_dist[r['decision']] += 1
    
    # Convert counts to percentages
    total = len(recommendations)
    platform_dist = {k: round((v / total) * 100, 1) for k, v in platform_dist.items()}
    decision_dist = {k: round((v / total) * 100, 1) for k, v in decision_dist.items()}
    
    return {
        'total_recommendations': total,
        'avg_score': round(total_score / total, 2) if total else 0.0,
        'scheduled_percent': round((scheduled / total) * 100, 1) if total else 0,
        'platform_distribution': dict(platform_dist),
        'decision_distribution': dict(decision_dist)
    }


def generate_recommendations(input_dir: str) -> Tuple[List[Dict], Dict]:
    """Generate recommendations from CSV data in input directory."""
    creators = read_creators(f"{input_dir}/creators.csv")
    activity, platforms = read_platform_activity(f"{input_dir}/platform_activity.csv")
    hist_data = read_historical(f"{input_dir}/historical_engagement.csv")
    content = read_content(f"{input_dir}/content.csv")

    recommendations = []
    for item in content:
        rec = choose_best_for_item(item, platforms, activity, hist_data, creators)
        recommendations.append(rec)

    metrics = calculate_metrics(recommendations)
    
    return recommendations, metrics


def init_db(db_path: str = "recommendations.db"):
    """Initialize SQLite database for storing recommendation requests."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            request_type TEXT,
            input_data TEXT,
            output_data TEXT,
            metrics TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()


def save_request(
    request_type: str,
    input_data: str,
    output_data: str,
    metrics: str,
    db_path: str = "recommendations.db"
):
    """Save a recommendation request to the database."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO requests (request_type, input_data, output_data, metrics)
        VALUES (?, ?, ?, ?)
    ''', (request_type, input_data, output_data, metrics))
    
    conn.commit()
    conn.close()
