import pandas as pd

# =========================
# LOAD DATASETS
# =========================

historical_df = pd.read_csv("data/raw/historical_engagement.csv")

platform_df = pd.read_csv("data/raw/platform_activity.csv")

content_df = pd.read_csv("data/raw/content.csv")

# =========================
# CLEAN DATA
# =========================

historical_df["avg_engagement"] = pd.to_numeric(
    historical_df["avg_engagement"],
    errors="coerce"
)

historical_df.dropna(inplace=True)

# =========================
# RECOMMENDATION FUNCTION
# =========================

def get_best_recommendation(
    creator_id,
    content_type,
    created_timestamp,
    time_sensitivity
):

    # Filter creator/content
    filtered = historical_df[
        (historical_df["creator_id"] == creator_id) &
        (historical_df["content_type"] == content_type)
    ]

    best_score = -1
    best_platform = None
    best_time = None

    # =========================
    # SCORING ENGINE
    # =========================

    for _, row in filtered.iterrows():

        platform = row["platform"]
        time_slot = row["time_slot"]
        engagement = row["avg_engagement"]

        # Platform activity lookup
        activity_row = platform_df[
            (platform_df["platform"] == platform) &
            (platform_df["time_slot"] == time_slot)
        ]

        if activity_row.empty:
            continue

        activity_score = activity_row.iloc[0]["activity_score"]

        # Base score
        final_score = engagement * activity_score

        # YouTube bonus for LONG content
        if content_type == "LONG" and platform == "YouTube":
            final_score *= 1.15

        # Instagram bonus for SHORT content
        if content_type == "SHORT" and platform == "Instagram":
            final_score *= 1.10

        # Best scoring result
        if final_score > best_score:
            best_score = final_score
            best_platform = platform
            best_time = time_slot

    # =========================
    # DECISION LOGIC
    # =========================

    time_difference = abs(best_time - created_timestamp)

    # HIGH urgency
    if time_sensitivity == "HIGH":

        if time_difference <= 4:
            action = "POST_NOW"
        else:
            action = "SCHEDULE"

    # MEDIUM urgency
    elif time_sensitivity == "MEDIUM":

        if time_difference <= 2:
            action = "POST_NOW"
        else:
            action = "SCHEDULE"

    # LOW urgency
    else:

        if time_difference <= 1:
            action = "POST_NOW"
        else:
            action = "SCHEDULE"

    # =========================
    # REASONING ENGINE
    # =========================

    reasons = []

    if best_platform == "YouTube":
        reasons.append(
            "YouTube performs better for LONG content."
        )

    if best_platform == "Instagram":
        reasons.append(
            "Instagram shows stronger SHORT content engagement."
        )

    if best_time >= 18:
        reasons.append(
            "Peak audience activity detected during evening hours."
        )

    if action == "SCHEDULE":
        reasons.append(
            "Scheduling at this time improves expected engagement."
        )

    # =========================
    # RETURN RESULT
    # =========================

    return {
        "creator_id": creator_id,
        "content_type": content_type,
        "uploaded_at": created_timestamp,
        "time_sensitivity": time_sensitivity,
        "recommended_platform": best_platform,
        "recommended_time": int(best_time),
        "expected_engagement": round(best_score, 3),
        "action": action,
        "reasons": reasons
    }


# =========================
# TESTING
# =========================

if __name__ == "__main__":

    result = get_best_recommendation(
        creator_id=1,
        content_type="LONG",
        created_timestamp=10,
        time_sensitivity="HIGH"
    )

    print(result)