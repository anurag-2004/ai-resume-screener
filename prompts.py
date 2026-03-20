RESUME_ANALYSIS_PROMPT = """
You are an expert technical recruiter. Analyze the resume below against the job description and return a structured JSON evaluation.

## Job Description:
{job_description}

## Resume:
{resume_text}

## Candidate Name:
{candidate_name}

Return ONLY valid JSON, no markdown, no explanation, exactly in this format:
{{
  "candidate_name": "<name>",
  "score": <integer 0-100>,
  "strengths": ["<strength 1>", "<strength 2>", "<strength 3>"],
  "gaps": ["<gap 1>", "<gap 2>", "<gap 3>"],
  "recommendation": "<Strong Fit | Moderate Fit | Not Fit>",
  "summary": "<2-3 sentence overall summary of the candidate>"
}}

Scoring Guide:
- 85-100: Strong Fit — meets almost all requirements
- 60-84: Moderate Fit — meets core requirements, has some gaps
- 0-59: Not Fit — significant misalignment

Be specific, fair, and grounded in the resume content. Do not hallucinate skills.
"""

RANKING_PROMPT = """
You are a hiring manager. Given the following candidate evaluations (as JSON list), produce a final ranked summary.

Evaluations:
{evaluations}

Return ONLY valid JSON as a list, ranked from highest to lowest score:
[
  {{
    "rank": 1,
    "candidate_name": "<name>",
    "score": <score>,
    "recommendation": "<recommendation>",
    "one_liner": "<one sentence hiring justification>"
  }},
  ...
]
"""