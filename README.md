# Creator Content Posting Optimization System

## Team Information
- **Team Name**: Byte_Club
- **Year**: 2
- **All-Female Team**: No

## Architecture Overview

Our system uses a deterministic multi-factor scoring approach that jointly optimizes platform selection and posting time. For optimal posting time determination, we evaluate all 24 hourly slots for each platform and select the future slot (at or after content creation time) with the highest engagement score. Platform selection employs a combined strategy that scores Instagram and YouTube side-by-side rather than independently. We balance platform activity patterns with creator-specific engagement through a weighted scoring formula: 50% historical creator-platform-content-type engagement, 40% platform hourly activity score, and 10% content-platform compatibility match. Missing historical data triggers fallback to creator-platform averages, then platform-content averages, ensuring every item receives valid recommendations. For immediate versus scheduled posting, we compare the best current-slot score against the best future-slot score using time-sensitivity thresholds (High: 95%, Medium: 85%, Low: 70%). If current posting meets the threshold multiplied by future score, we recommend immediate posting; otherwise, we schedule for optimal time.

---

*Keep your description concise and focused on your core decision-making logic.*

**Note:** Please do not change the format or spelling of anything in this README. The fields are extracted using a script, so any changes to the structure or formatting may break the extraction process.
