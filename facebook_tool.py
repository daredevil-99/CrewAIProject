import re
import requests
from typing import Dict, Any, List
from tenacity import retry, stop_after_attempt, wait_exponential

GRAPH_BASE = "https://graph.facebook.com/v21.0"

def _extract_hashtags(text: str) -> List[str]:
    if not text:
        return []
    return sorted(set([h.lower() for h in re.findall(r"#\w+", text)]))

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8))
def fetch_facebook_prospect_data(page_id: str, page_access_token: str) -> Dict[str, Any]:
    page_fields = ",".join([
        "id",
        "name",
        "about",
        "location",
        "category",
        "fan_count"
    ])
    page_url = f"{GRAPH_BASE}/{page_id}"
    page = requests.get(page_url, params={"fields": page_fields, "access_token": page_access_token}).json()

    posts_fields = ",".join([
        "id",
        "message",
        "created_time",
        "permalink_url",
        "story"
    ])
    posts_url = f"{GRAPH_BASE}/{page_id}/posts"
    posts_resp = requests.get(posts_url, params={"fields": posts_fields, "access_token": page_access_token}).json()
    posts_list = posts_resp.get("data", []) or []

    all_tags = []
    for p in posts_list:
        text = p.get("message") or p.get("story") or ""
        all_tags.extend(_extract_hashtags(text))

    prospect = {
        "platform": "Facebook",
        "platform_profile_id": page.get("id"),
        "handle": None,  # FB page username/slug is a separate field; not always available without perms
        "display_name": page.get("name"),
        "bio": page.get("about"),
        "website": None,   # Not always provided on the Page node without additional edges
        "category": page.get("category"),
        "location": None,
        "followers_count": page.get("fan_count"),
        "extra_profile": {k: v for k, v in page.items() if k not in ["id", "name", "about", "location", "category", "fan_count"]},
        "hashtags": sorted(set(all_tags)),
        "posts": []
    }

    # Location can be a dict with city/state/country, flatten to a string if present
    loc = page.get("location")
    if isinstance(loc, dict):
        prospect["location"] = ", ".join([str(v) for v in [loc.get("city"), loc.get("state"), loc.get("country")] if v])

    for p in posts_list:
        text = p.get("message") or p.get("story") or ""
        prospect["posts"].append({
            "platform_id": p.get("id"),
            "text": text,
            "permalink": p.get("permalink_url"),
            "created_time": p.get("created_time"),
            "media_type": None,
            "media_url": None,
            "location": None,
            "hashtags": _extract_hashtags(text),
        })

    return prospect
