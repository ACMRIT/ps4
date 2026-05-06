# Creator Content Posting Optimization System

## Team Information
- **Team Name**: Byte_Club
- **Year**: 2
- **All-Female Team**: No

## Architecture Overview

We use a deterministic scoring system that evaluates every valid platform and hour combination for each content item. For each candidate, the score combines historical engagement for the creator, platform, content type, and time slot with the hourly platform activity score and the creator’s base engagement. If exact historical data is missing, we fall back to creator-platform averages, then platform-content averages, then a global average, so every item still gets a valid recommendation. The optimal posting time is the highest-scoring future slot after the content is created, with deterministic tie-breaking by earlier time and then platform name. Platform choice is made jointly with timing, so Instagram and YouTube are compared side by side rather than independently. To decide whether to post immediately or schedule, we compare the best current-slot score with the best future-slot score and use the content’s time sensitivity to bias toward faster posting for urgent items.

---

*Keep your description concise and focused on your core decision-making logic.*

**Note:** Please do not change the format or spelling of anything in this README. The fields are extracted using a script, so any changes to the structure or formatting may break the extraction process.
