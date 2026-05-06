# Creator Content Posting Optimization System

## Team Information
- **Team Name**: [SMK]
- **Year**: [1st year]
- **All-Female Team**: [No]

## Architecture Overview
Our system analyzes creator engagement history, content type, platform activity trends, and time sensitivity to determine the most effective posting strategy. The backend processes historical engagement data together with hourly platform activity patterns to calculate an expected engagement score for each platform and posting window. Based on this score, the system recommends the optimal posting time and platform for maximizing audience reach and engagement.

The platform selection strategy compares creator-specific performance across Instagram and YouTube for different content formats such as SHORT and LONG content. The recommendation engine combines historical creator engagement with real-time platform activity weighting to ensure that decisions are not only globally optimal but also personalized to each creator’s posting behavior and audience interaction history.

To decide between immediate posting and scheduling, the system evaluates the urgency level of the content using time sensitivity categories such as High, Medium, and Low. High sensitivity content is prioritized for immediate publishing during active engagement windows, while lower priority content is intelligently scheduled for peak audience activity periods to improve expected engagement performance.

The overall architecture follows a full-stack workflow where the frontend dashboard communicates with a FastAPI backend through REST APIs. The backend processes CSV-based datasets, performs recommendation scoring, and returns optimized posting strategies, analytics metrics, and dynamic content pipeline data to the frontend. The dashboard visualizes this data through analytics cards, live content pipeline tracking, and an AI-powered platform optimizer, creating a seamless user flow from content analysis to final posting recommendation.

**Instructions**: Describe your approach in 200 words or less. Address the following:

Our system determines the optimal posting time by combining creator engagement history with platform activity patterns across different hourly time slots. The recommendation engine calculates an engagement score using historical performance data and platform activity weights to identify the time window with the highest expected audience interaction.

To select between Instagram and YouTube, the system compares creator-specific engagement trends for different content formats such as SHORT and LONG content. Instagram is prioritized for highly engaging short-form content, while YouTube is preferred when long-form content shows stronger historical performance and audience retention.

The system balances platform-wide activity trends with creator-specific engagement by applying weighted scoring. Global platform activity helps identify peak audience windows, while creator history personalizes recommendations according to the creator’s previous engagement performance, ensuring that recommendations are both data-driven and creator-focused.

For deciding between immediate posting and scheduling, the system evaluates the time sensitivity of the content. High-priority or trending content is recommended for immediate posting during active audience windows, while medium and low sensitivity content is scheduled strategically to maximize expected engagement and avoid audience saturation.

---

*Keep your description concise and focused on your core decision-making logic.*

**Note:** Please do not change the format or spelling of anything in this README. The fields are extracted using a script, so any changes to the structure or formatting may break the extraction process.
