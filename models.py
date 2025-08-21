from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class Post(BaseModel):
    platform_id: str
    text: Optional[str] = None
    permalink: Optional[str] = None
    created_time: Optional[str] = None
    media_type: Optional[str] = None
    media_url: Optional[str] = None
    location: Optional[str] = None
    hashtags: List[str] = Field(default_factory=list)

class Prospect(BaseModel):
    platform: str                      # "Instagram" | "Facebook"
    platform_profile_id: Optional[str] = None  # Changed: Made optional to handle API errors
    handle: Optional[str] = None       # username (IG) or page name slug if available
    display_name: Optional[str] = None # page name or IG name if available
    bio: Optional[str] = None
    website: Optional[str] = None
    category: Optional[str] = None     # FB Page category, if any
    location: Optional[str] = None     # Page location or extracted
    followers_count: Optional[int] = None
    extra_profile: Dict[str, Any] = Field(default_factory=dict)
    hashtags: List[str] = Field(default_factory=list)
    posts: List[Post] = Field(default_factory=list)
    
    # Add validation method to check if prospect has valid data
    def is_valid_prospect(self) -> bool:
        """Check if prospect has meaningful data (not just error responses)"""
        return (
            self.platform_profile_id is not None or
            self.handle is not None or 
            self.display_name is not None or
            self.bio is not None or
            len(self.posts) > 0
        )
    
    def has_api_error(self) -> bool:
        """Check if prospect contains API error information"""
        return 'error' in self.extra_profile