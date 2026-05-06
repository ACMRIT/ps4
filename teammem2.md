# Team Sync Plan (Immediate — 1–2 hours)

**Goal:** Produce judge-ready artifacts quickly: `recommendations.csv`, a 200-word architecture blurb in `README.md`, and a small set of unit checks.

- **Member A (You)** — Data & Docs (30m)
  - Run the recommender and confirm `recommendations.csv` exists and looks valid.
  - Add the 200‑word architecture paragraph to `README.md` explaining the scoring and scheduling logic.
  - Push commits to the shared branch and report status in the channel.

- **Member B (Friend)** — Core & Tests (45m)
  - Add a small unit test file `tests/test_recommend.py` covering:
    - fallback lookup when historical cell missing,
    - deterministic tie-break ordering,
    - now-vs-schedule threshold behavior.
  - Enforce `cooldown_hours` in `recommend.py` so scheduled slots respect creator cooldown.
  - Tune `WAIT_THRESH` if needed and push changes.

- **Member C** — QA & Submission (30m)
  - Run the pipeline, run tests, compute quick metrics (avg predicted score, scheduled %).
  - Validate the CSV schema (columns: content_id, platform, time_slot, decision).
  - Create final zip of artifacts: `recommendations.csv`, updated `README.md`, `plan.md`, and a short `notes.txt`.

**Sync checkpoints**
- 30 minutes: quick status ping (who's blocked, quick fixes).
- 75–90 minutes: final merge + run pipeline + produce final `recommendations.csv`.

**Commands (copyable)**
```bash
python recommend.py --input-dir data/raw --output recommendations.csv
python -m pytest -q
git add recommend.py README.md recommendations.csv
git commit -m "MVP: recommender + README blurb"
git push origin HEAD
```

**Acceptance checklist before submission**
- `recommendations.csv` present and has 4 columns.
- README contains the architecture paragraph (<=200 words).
- Tests pass locally.
- No outstanding blocker issues in `ISSUES.md` tagged critical.

If you want, I can implement the cooldown enforcement and add the unit test file now — say "implement now" and I'll do it.
