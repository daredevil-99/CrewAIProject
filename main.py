import os
import json
from dotenv import load_dotenv
from crewai import Crew, Process
from models import Prospect
from db_tool import init_db, store_prospect
from agents import instagram_agent, facebook_agent, db_agent
from tasks import instagram_task, facebook_task, db_store_task
from instagram_tool import fetch_instagram_prospect_data
from facebook_tool import fetch_facebook_prospect_data

def main():
    load_dotenv()

    # --- tokens / ids ---
    ig_user_id = os.getenv("IG_USER_ID")
    ig_token   = os.getenv("IG_ACCESS_TOKEN")
    fb_page_id = os.getenv("FB_PAGE_ID")
    fb_token   = os.getenv("FB_PAGE_ACCESS_TOKEN")

    assert ig_user_id and ig_token and fb_page_id and fb_token, "Missing IG/FB IDs or tokens in .env"

    # --- init DB ---
    init_db()

    print("🚀 Starting AI Outreach Engine...")
    print(f"📱 Instagram User ID: {ig_user_id}")
    print(f"📘 Facebook Page ID: {fb_page_id}")

    # Option 1: Direct approach (bypass CrewAI tools for now)
    print("\n=== Fetching Data Directly ===")
    
    try:
        # Fetch Instagram data
        print("📱 Fetching Instagram data...")
        ig_data = fetch_instagram_prospect_data(ig_user_id, ig_token)
        ig_prospect = Prospect(**ig_data)
        print(f"✅ Instagram data fetched: {ig_prospect.handle or ig_prospect.display_name}")
        
        # Fetch Facebook data  
        print("📘 Fetching Facebook data...")
        fb_data = fetch_facebook_prospect_data(fb_page_id, fb_token)
        fb_prospect = Prospect(**fb_data)
        print(f"✅ Facebook data fetched: {fb_prospect.handle or fb_prospect.display_name}")
        
        # Store both prospects
        prospects = [ig_prospect.model_dump(), fb_prospect.model_dump()]
        
        print("\n=== Storing Data ===")
        stored_results = []
        for i, prospect in enumerate(prospects, 1):
            result = store_prospect(prospect)
            stored_results.append(result)
            platform = prospect.get('platform', 'Unknown')
            print(f"✅ {platform} prospect stored with ID: {result.get('id', 'Unknown')}")
        
        print(f"\n🎉 Successfully processed {len(prospects)} prospects!")
        return stored_results
        
    except Exception as e:
        print(f"❌ Direct approach failed: {e}")
        print("\n=== Falling back to CrewAI approach ===")
        
        # Option 2: CrewAI approach (fallback)
        try:
            # --- build fetch tasks ---
            ig_task = instagram_task(instagram_agent, ig_user_id, ig_token)
            fb_task = facebook_task(facebook_agent, fb_page_id, fb_token)

            # --- crew for fetch phase ---
            fetch_crew = Crew(
                agents=[instagram_agent, facebook_agent],
                tasks=[ig_task, fb_task],
                process=Process.sequential,
                verbose=True,
            )
            
            print("🤖 Starting CrewAI fetch crew...")
            fetch_results = fetch_crew.kickoff()

            # Process results
            prospects = []
            results_list = fetch_results if isinstance(fetch_results, list) else [fetch_results]
            
            for res in results_list:
                # Try to extract JSON from agent response
                if isinstance(res, str):
                    try:
                        # Try direct JSON parse first
                        data = json.loads(res)
                    except json.JSONDecodeError:
                        # Look for JSON block in response
                        start = res.find("{")
                        end = res.rfind("}")
                        if start >= 0 and end > start:
                            json_str = res[start:end+1]
                            data = json.loads(json_str)
                        else:
                            print(f"⚠️ Could not parse JSON from: {res[:100]}...")
                            continue
                else:
                    data = res

                # Validate with Pydantic
                try:
                    prospect = Prospect(**data)
                    prospects.append(prospect.model_dump())
                    print(f"✅ Validated prospect: {prospect.platform}")
                except Exception as validation_error:
                    print(f"❌ Validation failed for prospect: {validation_error}")
                    continue

            # Store prospects using direct DB calls (more reliable than CrewAI for storage)
            print(f"\n=== Storing {len(prospects)} Prospects ===")
            store_results = []
            for prospect in prospects:
                try:
                    result = store_prospect(prospect)
                    store_results.append(result)
                    print(f"✅ Stored {prospect['platform']} prospect: {result}")
                except Exception as store_error:
                    print(f"❌ Storage failed: {store_error}")
                    
            return store_results
            
        except Exception as crew_error:
            print(f"❌ CrewAI approach also failed: {crew_error}")
            raise

if __name__ == "__main__":
    try:
        results = main()
        print("\n" + "="*50)
        print("🎉 FINAL RESULTS:")
        for i, result in enumerate(results, 1):
            print(f"{i}. {result}")
    except Exception as e:
        print(f"\n❌ Application failed: {e}")
        print("💡 Check your .env file, API tokens, and network connection.")