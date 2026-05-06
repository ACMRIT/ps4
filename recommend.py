#!/usr/bin/env python3
"""Minimal deterministic recommender for the competition dataset.

Usage: python recommend.py --input-dir data/raw --output recommendations.csv
"""
import csv
import argparse
from collections import defaultdict


def _clean_row(row):
    # Normalize header keys (strip BOM, quotes, whitespace)
    return { (k or '').strip().lstrip('\ufeff').strip('"').strip(): v for k, v in row.items() }


def read_creators(path):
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


def read_platform_activity(path):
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


def read_historical(path):
    hist = {}
    # also compute fallback aggregates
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


def read_content(path):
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


def choose_best_for_item(item, platforms, activity, hist_data, creator_avgs, platform_content_avgs, global_avg, creators):
    hist, _, _, _ = hist_data
    cid = item['creator_id']
    cbase = creators.get(cid, {}).get('base', 1.0)
    created = item['created_timestamp']
    sens = item['time_sensitivity']
    threshold = WAIT_THRESH.get(sens, 0.85)

    candidates = []
    for p in platforms:
        for t in range(24):
            # lookup historical engagement with fallbacks
            hkey = (cid, p, item['content_type'], t)
            if hkey in hist:
                hval = hist[hkey]
            else:
                hval = creator_avgs.get((cid, p)) or platform_content_avgs.get((p, item['content_type'])) or global_avg

            activity_score = activity.get(p, {}).get(t, 0.6)
            score = hval * activity_score * cbase
            candidates.append((score, p, t))

    # deterministic ordering: score desc, time asc, platform asc
    candidates_sorted = sorted(candidates, key=lambda x: (-x[0], x[2], x[1]))
    best_all = candidates_sorted[0]

    # best now (slot == created)
    now_candidates = [c for c in candidates_sorted if c[2] == created]
    now_best = now_candidates[0] if now_candidates else (0.0, platforms[0], created)

    # best future (slot >= created)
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

    return {
        'content_id': item['content_id'],
        'platform': chosen[1],
        'time_slot': chosen[2],
        'decision': decision,
        'predicted_score': chosen[0]
    }


def main(input_dir, output_path):
    creators = read_creators(f"{input_dir}/creators.csv")
    activity, platforms = read_platform_activity(f"{input_dir}/platform_activity.csv")
    hist_data = read_historical(f"{input_dir}/historical_engagement.csv")
    content = read_content(f"{input_dir}/content.csv")

    results = []
    total_score = 0.0
    scheduled = 0
    for item in content:
        rec = choose_best_for_item(item, platforms, activity, hist_data, hist_data[1], hist_data[2], hist_data[3], creators)
        results.append(rec)
        total_score += rec['predicted_score']
        if rec['decision'] == 'SCHEDULE':
            scheduled += 1

    # write output
    with open(output_path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['content_id', 'platform', 'time_slot', 'decision'])
        w.writeheader()
        for r in results:
            w.writerow({k: r[k] for k in ['content_id', 'platform', 'time_slot', 'decision']})

    n = len(results)
    avg_pred = total_score / n if n else 0.0
    print(f"Wrote {output_path} — items={n}, avg_predicted_score={avg_pred:.3f}, scheduled={scheduled}/{n}")


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--input-dir', default='data/raw')
    p.add_argument('--output', default='recommendations.csv')
    args = p.parse_args()
    main(args.input_dir, args.output)
