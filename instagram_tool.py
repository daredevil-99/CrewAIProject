import os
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
def fetch_instagram_prospect_data(ig_user_id: str, access_token: str) -> Dict[str, Any]:
    # IG User profile
    user_fields = ",".join([
        "id",
        "username",
        "biography",
        "website",
        # Some fields require additional permissions; keep to safe public/profile fields
        # "followers_count",    # requires permissions
        # "name"                # often not available on IG Graph; username is canonical
    ])
    user_url = f"{GRAPH_BASE}/{ig_user_id}"
    profile = requests.get(user_url, params={"fields": user_fields, "access_token": access_token}).json()

    # Media (recent posts)
    media_fields = ",".join([
        "id",
        "caption",
        "timestamp",
        "permalink",
        "media_type",
        "media_url",
        # "location" field is not consistently present; try if available
        "location"
    ])
    media_url = f"{GRAPH_BASE}/{ig_user_id}/media"
    media_resp = requests.get(media_url, params={"fields": media_fields, "access_token": access_token}).json()
    media_list = media_resp.get("data", []) or []

    # Collect hashtags from all captions
    all_tags = []
    for m in media_list:
        all_tags.extend(_extract_hashtags(m.get("caption", "")))

    # Normalize
    prospect = {
        "platform": "Instagram",
        "platform_profile_id": profile.get("id"),
        "handle": profile.get("username"),
        "display_name": None,  # IG Graph doesn't expose a distinct display name reliably
        "bio": profile.get("biography"),
        "website": profile.get("website"),
        "category": None,
        "location": None,  # Not a profile field; can be present per-post
        "followers_count": None,  # requires extra perms
        "extra_profile": {k: v for k, v in profile.items() if k not in ["id", "username", "biography", "website"]},
        "hashtags": sorted(set(all_tags)),
        "posts": []
    }

    for m in media_list:
        prospect["posts"].append({
            "platform_id": m.get("id"),
            "text": m.get("caption"),
            "permalink": m.get("permalink"),
            "created_time": m.get("timestamp"),
            "media_type": m.get("media_type"),
            "media_url": m.get("media_url"),
            "location": (m.get("location") or None),
            "hashtags": _extract_hashtags(m.get("caption", "")),
        })

    return prospect
