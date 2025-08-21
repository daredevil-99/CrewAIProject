from crewai import Task, Agent
from typing import Dict, Any
from agents import instagram_agent, facebook_agent, db_agent
from instagram_tool import fetch_instagram_prospect_data
from facebook_tool import fetch_facebook_prospect_data
from db_tool import store_prospect

# Since you mentioned BaseTool import issues and you're using CrewAI 0.157.0,
# let's create simple tool functions that CrewAI can work with directly

def instagram_prospect_tool(ig_user_id: str, access_token: str) -> dict:
    """Tool wrapper for Instagram prospect fetching"""
    try:
        return fetch_instagram_prospect_data(ig_user_id, access_token)
    except Exception as e:
        return {"error": str(e), "platform": "Instagram"}

def facebook_prospect_tool(page_id: str, access_token: str) -> dict:
    """Tool wrapper for Facebook prospect fetching"""
    try:
        return fetch_facebook_prospect_data(page_id, access_token)
    except Exception as e:
        return {"error": str(e), "platform": "Facebook"}

def database_store_tool(prospect_data: dict) -> dict:
    """Tool wrapper for storing prospect data"""
    try:
        return store_prospect(prospect_data)
    except Exception as e:
        return {"error": str(e), "status": "failed"}

def instagram_task(agent: Agent, ig_user_id: str, access_token: str):
    return Task(
        description=(
            f"Fetch Instagram prospect data for user ID: {ig_user_id}. "
            f"Use the instagram_prospect_tool with ig_user_id='{ig_user_id}' and access_token='{access_token}'. "
            "Return a properly formatted JSON object that matches the Prospect schema with all required fields."
        ),
        agent=agent,
        expected_output=(
            "A JSON object containing prospect data with fields: platform, platform_profile_id, "
            "handle, display_name, bio, website, followers_count, hashtags, and posts array."
        ),
        # Remove tools parameter for now - let the agent handle the API calls directly
    )

def facebook_task(agent: Agent, page_id: str, access_token: str):
    return Task(
        description=(
            f"Fetch Facebook prospect data for page ID: {page_id}. "
            f"Use the facebook_prospect_tool with page_id='{page_id}' and access_token='{access_token}'. "
            "Return a properly formatted JSON object that matches the Prospect schema with all required fields."
        ),
        agent=agent,
        expected_output=(
            "A JSON object containing prospect data with fields: platform, platform_profile_id, "
            "handle, display_name, bio, website, category, location, followers_count, hashtags, and posts array."
        ),
        # Remove tools parameter for now - let the agent handle the API calls directly
    )

def db_store_task(agent: Agent, prospect: Dict[str, Any]):
    return Task(
        description=(
            f"Store the following prospect data into MongoDB: {prospect}. "
            "Use the database_store_tool to insert this data and return the result with status and ID."
        ),
        agent=agent,
        expected_output="A JSON object with 'status' and 'id' fields indicating successful storage.",
        # Remove tools parameter for now
    )