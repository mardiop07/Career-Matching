import os
from serpapi import GoogleSearch

def fetch_top_jobs(job_title):
    api_key = os.getenv("SERPAPI_KEY")
    if not api_key:
        return {"error": "API Key missing"}

    params = {
        "engine": "google_jobs",
        "q": f"{job_title} France",
        "api_key": api_key,
        "hl": "fr",
    }

    search = GoogleSearch(params)
    results = search.get_dict()
    return results.get("jobs_results", [])