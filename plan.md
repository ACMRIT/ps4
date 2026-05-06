# 1‑Day Sprint Plan — High-Impact MVP (Win-focused)

Goal: produce a deterministic, explainable recommender that maximizes engagement under the competition scoring rules with minimal engineering risk.

Principles
- Keep it deterministic and reproducible (no ML training).
- Prioritise correctness, explainability, and a clean output format the judges can score easily.
- Trade off optimality for speed: simple multiplicative scoring is fast and effective given the data.

Core deliverable (2–4 hours)
- A single Python script `recommend.py` that reads `data/raw/*.csv` and writes `recommendations.csv` with columns: `content_id, platform, time_slot, decision` where `decision` is POST_NOW or SCHEDULE.
- A one‑paragraph architecture in README.md (200 words max) describing scoring logic.

Minimal scoring formula (deterministic)
- For each content item and candidate (platform, time_slot):
  score = historical_avg_engagement * platform_activity_score * creator_base_engagement * content_type_factor * cooldown_penalty

- Tie-breaker: higher score → earlier time_slot → platform alphabetical.

Quick fallback rules
- Missing historical cell: use (creator_platform_avg) → (platform_content_avg) → global_avg.
- If creator not found: use platform_content_avg → global_avg.

Now vs Schedule decision
- Compute best_score_at_now (slot = created_timestamp) and best_future_score (best slot after now); if now_score >= future_score * wait_threshold(decision), choose POST_NOW else SCHEDULE.
- Use time_sensitivity to set wait_threshold (High: 0.95, Medium: 0.85, Low: 0.7).

Team roles (3 people, parallel work)
- Person A (30–60m): Implement robust CSV loaders + validation + fallback averages.
- Person B (60–90m): Implement scoring, joint optimizer, tie-breaks + unit tests for edge cases.
- Person C (30–60m): Implement output writer, quick metrics (mean predicted engagement), README architecture blurb, and run final script.

Execution checklist (hours estimate)
1. Loaders & validation — 30–45m (A)
2. Scoring + optimizer — 60–90m (B)
3. Now/schedule logic + tie-breaks — 30m (B)
4. Output, tests, README paragraph — 30–45m (C)
5. Run end‑to‑end, quick sweep fixes — 15–30m (All)

Acceptance criteria (what to show judges)
- `recommendations.csv` for provided content set.
- Simple metrics summary (average predicted engagement, % scheduled vs posted now).
- README with architecture paragraph and explanation of deterministic decisions.

Quick run instructions (once code exists)
```bash
python recommend.py --input-dir data/raw --output recommendations.csv
```

Notes and shortcuts to maximize score in few hours
- Tune multiplicative weights by eyeballing historical patterns (no heavy optimization). Prioritise getting correct fallbacks and determinism.
- Make tie-breaks explicit in code to avoid flaky outputs.
- Deliver clear README paragraph explaining why your heuristic is robust — judges like interpretable, justified choices.

If you approve this, I will create a minimal `recommend.py` scaffold and a small test harness so you can run within the hour.
