from crewai.tools import BaseTool
from instagram_tool import fetch_instagram_prospect_data
from facebook_tool import fetch_facebook_prospect_data
from db_tool import store_prospect
from crewai import Agent
import chromadb

# Try different import paths for BaseTool based on CrewAI version
try:
    from crewai_tools import BaseTool
except ImportError:
    try:
        from crewai.tools import BaseTool
    except ImportError:
        try:
            from crewai.tools import BaseTool
        except ImportError:
            # If all else fails, create a simple base class
            from typing import Any
            class BaseTool:
                name: str = ""
                description: str = ""
                
                def _run(self, *args, **kwargs) -> Any:
                    raise NotImplementedError("Subclasses must implement _run method")

from instagram_tool import fetch_instagram_prospect_data
from facebook_tool import fetch_facebook_prospect_data
from db_tool import store_prospect
from crewai import Agent

# Instagram Tool
class InstagramProspectTool(BaseTool):
    name: str = "InstagramProspectTool"
    description: str = "Fetch prospect data from Instagram Graph API given ig_user_id and access_token"

    def _run(self, ig_user_id: str, access_token: str):
        """Executes the tool logic."""
        return fetch_instagram_prospect_data(ig_user_id, access_token)


# Facebook Tool
class FacebookProspectTool(BaseTool):
    name: str = "FacebookProspectTool"
    description: str = "Fetch prospect data from Facebook Graph API given page_id and access_token"

    def _run(self, page_id: str, access_token: str):
        """Executes the tool logic."""
        return fetch_facebook_prospect_data(page_id, access_token)


# Database Tool
class DatabaseStoreTool(BaseTool):
    name: str = "DatabaseStoreTool"
    description: str = "Store normalized prospect JSON into PostgreSQL"

    def _run(self, prospect_json: dict):
        """Executes the tool logic."""
        return store_prospect(prospect_json)


# Instantiate tools
insta_tool = InstagramProspectTool()
fb_tool = FacebookProspectTool()
db_tool = DatabaseStoreTool()

# Agents
instagram_agent = Agent(
    role="Fetches Instagram prospect data using the official Meta Instagram Graph API",
    goal="Return normalized prospect data for an Instagram Business/Creator account",
    backstory="Expert in Instagram Graph API, knows fields and rate limits.",
    tools=[insta_tool],
    allow_delegation=False,
    verbose=True,
)

facebook_agent = Agent(
    role="Fetches Facebook Page prospect data using the official Graph API",
    goal="Return normalized prospect data for a Facebook Page",
    backstory="Knows Pages API, permissions and pagination.",
    tools=[fb_tool],
    allow_delegation=False,
    verbose=True,
)

db_agent = Agent(
    role="Stores normalized prospect data into PostgreSQL",
    goal="Persist each Prospect to the prospects table",
    backstory="DB expert focusing on safe upserts/inserts and schema hygiene.",
    tools=[db_tool],
    allow_delegation=False,
    verbose=True,
)