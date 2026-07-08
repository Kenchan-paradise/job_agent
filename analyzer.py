from anthropic import Anthropic
from config import ANTHROPIC_API_KEY, COMPATIBILITY_THRESHOLD


client = Anthropic(api_key=ANTHROPIC_API_KEY)

def analyze_job(job, cv_text, preferences):
    """Ask Claude to score and summarise a job aganst the CV."""
    prompt = f"""You are a job search assistant. Evaluete how well this job matches the candidate.

CANDIDATE CV:
{cv_text[:3000]}

CANDIDATE PREFERENCES:
{preferences}

JOB LISTING:
Title: {job['title']}
Company: {job['company']}
Location: {job['location']}
Source: {job['source']}
Description: {job['raw_text'][:1000]}

Respond in JSON only, no ther text:
{{
    "compatibility_score": <integer 1-10>,
    "summary": "<summary of the position in under 100 words>",
    "compatibility_reason": "<one sentence explaining the score>"
}}"""

    response = client.messages.create(
        model = "claude_haiku_4_5_20251001",
        max_tokens = 300,
        messages = [{"role": "user", "content": prompt}]
    )

    import json
    raw = response.content[0].text.strip()
    #Strip markdown code fences if present
    raw = raw.replace("```json", "").replace("```", "").strip()
    return json.loads(raw)

def filter_and_analyze(jobs, cv_text, preferences):
    """Analyze all jobs, return only those above the threshold."""
    results = []
    total = len(jobs)

    for i, job in enumerate(jobs, 1):
        print(f"  Analyzing {i}/{total}: {job['title'][:50]}")
        try:
            analysis = analyze_job(job, cv_text, preferences)
            score = analysis.get("compatibility_score", 0)

            if score >= COMPATIBILITY_THRESHOLD:
                results.append({
                    **job,
                    "compatibility_score": score,
                    "summary": analysis.get("summary", ""),
                    "compatibility_reason": analysis.get("compatibility_reason", ""),
                })
                print(f"  ✓ Score {score}/10 - added")
            else:
                print(f"  x Score {score}/10 - below threshold, skipped")

        except Exception as e:
            print(f"  Error analysizing job: {e}")
            continue

    return results