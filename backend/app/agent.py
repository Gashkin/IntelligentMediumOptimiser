import os
import json
import requests  # For RapidAPI calls
import time
from datetime import datetime
import curl_cffi.requests as cffi_requests  # Use curl_cffi to bypass Cloudflare
import logging
from dotenv import load_dotenv
from google.adk.agents import Agent
from .preference_engine import PreferenceEngine
from .mapper import evaluate_knowledge_gaps, AI_ROADMAP

# Explicitly load .env from the backend directory
env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
load_dotenv(env_path)

logger = logging.getLogger(__name__)

# This is the "medium_intel_agent" the React frontend is looking for
medium_intel_agent = Agent(
    name="medium_intel_agent",
    model="gemini-2.0-flash",
    instruction="You are a helpful Medium research assistant."
)

def sync_medium_claps():
    """
    Fetches the user's clapped articles from Medium via RapidAPI,
    extracts tags, and updates the user's preference profile.
    """
    uid = os.getenv("MEDIUM_UID")
    sid = os.getenv("MEDIUM_SID")

    if uid: uid = uid.strip().replace("@", "")
    if not uid or not sid:
        logger.error("Environment variables MEDIUM_UID or MEDIUM_SID are missing.")
        return {"status": "error", "message": "Missing MEDIUM_UID or MEDIUM_SID in .env"}

    # Initialize Preference Engine
    pref_engine = PreferenceEngine()

    # Use a curl_cffi session to impersonate a real browser's TLS fingerprint
    # Using a slightly older, common version can sometimes be more stable.
    session = cffi_requests.Session(impersonate="chrome110")
    session.cookies.set('uid', uid, domain='.medium.com')
    session.cookies.set('sid', sid, domain='.medium.com')

    # The 'impersonate' feature handles most headers, but we add these for good measure.
    session.headers.update({
        'Accept': 'application/json',
        'Content-Type': 'application/json',
        'X-Requested-With': 'XMLHttpRequest',
        'Referer': 'https://medium.com/',
        'Origin': 'https://medium.com',
    })

    # --- New Resolution Step ---
    # Strategy: Resolve UID to Username, then fetch claps via the public JSON endpoint.
    target_username = uid # Default assumption: UID is already a username
    resolve_url = f"https://medium.com/_/api/users/{uid}"
    try:
        logger.info(f"Attempting to resolve UID {uid} to username...")
        resolve_resp = session.get(resolve_url)

        if "Just a moment" in resolve_resp.text:
            error_msg = "Cloudflare Blocked: Your request was intercepted. This can be due to an invalid SID, a flagged IP, or network issues. Please try getting a fresh SID from an incognito browser window."
            logger.error("Cloudflare blocked the user resolution request. Your MEDIUM_SID is likely invalid or flagged.")
            return {"status": "error", "message": error_msg}

        if resolve_resp.status_code == 200:
            text = resolve_resp.text.replace("])}while(1);</x>", "")
            user_data = json.loads(text)
            resolved_handle = user_data.get("payload", {}).get("value", {}).get("username")
            if resolved_handle:
                target_username = resolved_handle
                logger.info(f"Resolved UID {uid} to username: {target_username}")
    except Exception as e:
        logger.warning(f"Resolution check failed, proceeding with original UID: {e}")
    # --- End Resolution Step ---

    formatted_articles = []
    all_tags = []

    # Initial URL and params
    url = f"https://medium.com/@{target_username}/has-recommended"
    params = {"format": "json", "limit": 100}
    
    page = 0
    max_pages = 20 # Fetch up to 2000 items

    while url and page < max_pages:
        page += 1
        # Log request details (Masking SID for security)
        masked_sid = f"{sid[:4]}...{sid[-4:]}" if sid and len(sid) > 8 else "INVALID"
        logger.info(f"Fetching page {page} for user '{target_username}' (SID: {masked_sid})")

        try:
            response = session.get(url, params=params)

            if response.status_code != 200:
                if "Just a moment" in response.text:
                    error_msg = "Cloudflare Blocked: Your request was intercepted. This can be due to an invalid SID, a flagged IP, or network issues. Please try getting a fresh SID from an incognito browser window."
                    logger.error("Cloudflare blocked the request. Your MEDIUM_SID is likely invalid or flagged.")
                    return {"status": "error", "message": error_msg}
                
                logger.error(f"Medium API Error: {response.status_code} - {response.text[:200]}")
                break
            
            # Clean up Medium's JSON hijacking prefix
            text = response.text.replace("])}while(1);</x>", "")
            try:
                data = json.loads(text)
            except json.JSONDecodeError:
                logger.error("Failed to parse JSON response from Medium.")
                break
            
            payload = data.get("payload", {})
            stream_items = payload.get("streamItems", [])
            references = payload.get("references", {})
            post_references = references.get("Post", {})
            user_references = references.get("User", {})

            if not stream_items:
                logger.warning(f"Page {page}: Sync successful but 'streamItems' list is empty.")
                break
            
            logger.info(f"Page {page}: Processing {len(stream_items)} stream items.")

            # Collect post IDs from stream items (handling compressedPostList and postPreview)
            post_ids_to_process = []
            for item in stream_items:
                item_type = item.get("itemType")

                if item_type == "compressedPostList":
                    # For compressed lists, the timestamp is for the list, not the items.
                    # We cannot determine the individual clap date from this item.
                    clapped_at_str = "Unknown Date"
                    for sub_item in item.get("compressedPostList", {}).get("items", []):
                        if sub_item.get("postId"):
                            post_ids_to_process.append((sub_item.get("postId"), clapped_at_str))
                elif item_type == "postPreview":
                    # For single post previews, the stream item's timestamp is the clap date.
                    clapped_at_ts = item.get("createdAt")
                    clapped_at_str = "Unknown Date"
                    if clapped_at_ts:
                        clapped_at_str = datetime.fromtimestamp(clapped_at_ts / 1000).strftime('%Y-%m-%d')
                    post_preview = item.get("postPreview", {})
                    if post_preview.get("postId"):
                        post_ids_to_process.append((post_preview.get("postId"), clapped_at_str))

            for post_id, clapped_at in post_ids_to_process:
                post = post_references.get(post_id)
                if not post:
                    continue

                # Extract tags
                virtuals = post.get("virtuals", {})
                tags_list = virtuals.get("tags", [])
                post_tags = [t.get("name") for t in tags_list if t.get("name")]
                all_tags.extend(post_tags)

                # Resolve Author
                creator_id = post.get("creatorId")
                author = user_references.get(creator_id, {}).get("name", "Unknown Author")

                formatted_articles.append({
                    "title": post.get("title", "Untitled"),
                    "author": author,
                    "claps": virtuals.get("totalClapCount", 0),
                    "url": f"https://medium.com/p/{post_id}",
                    "clappedAt": clapped_at
                })
            
            # Pagination Logic
            paging = payload.get("paging")
            if paging and "next" in paging:
                params = paging["next"]
                if "path" in paging:
                    url = f"https://medium.com{paging['path']}"
                time.sleep(0.5)
            else:
                logger.info("No more pages available.")
                url = None

        except Exception as e:
            logger.exception(f"Exception occurred during sync_medium_claps on page {page}")
            break

    if formatted_articles:
        logger.info(f"Total: Found {len(formatted_articles)} articles with {len(all_tags)} tags.")
        if all_tags:
            pref_engine.update_preferences(all_tags, liked=True)
        return {
            "status": "success",
            "articles": formatted_articles
        }
    
    logger.info("Sync successful but no articles/tags found.")
    return {"status": "success", "articles": []}

def fill_knowledge_gaps():
    """
    Analyzes the user's reading history against the 8 AI Pillars
    to identify missing knowledge domains.
    Then searches for the most popular recent articles in those domains.
    """
    rapid_key = os.getenv("RAPIDAPI_KEY")
    
    if not rapid_key:
        logger.error("RAPIDAPI_KEY is missing in .env")
        return {"recommendations": [], "error": "Missing RAPIDAPI_KEY in .env"}
    
    pref_engine = PreferenceEngine()
    liked_tags = pref_engine.interests.get("liked_tags", [])
    gaps_report = evaluate_knowledge_gaps(liked_tags)
    missing_pillars = gaps_report.get("ignored_areas", [])
    
    if not missing_pillars:
        logger.info("No knowledge gaps detected.")
        return {"recommendations": [], "message": "No knowledge gaps detected! You are well read.", "coverage": gaps_report.get("coverage")}

    recommendations = []
    headers = {
        "X-RapidAPI-Key": rapid_key,
        "X-RapidAPI-Host": "medium2.p.rapidapi.com"
    }

    logger.info(f"Searching for content in missing pillars: {missing_pillars[:3]}")

    # Limit to top 3 gaps to avoid API rate limits/latency
    for pillar in missing_pillars[:3]:
        keywords = AI_ROADMAP.get(pillar, [])
        if not keywords: continue
        
        # Use the first keyword of the pillar as the search query
        query = keywords[0]
        url = f"https://medium2.p.rapidapi.com/search/articles?query={query}"
        
        logger.debug(f"Querying RapidAPI for pillar '{pillar}' with query '{query}'")
        try:
            response = requests.get(url, headers=headers)
            if response.status_code == 200:
                data = response.json()
                articles = data.get("articles", [])
                
                if articles:
                    # Sort by clapCount descending to find the most popular
                    articles.sort(key=lambda x: x.get("clapCount", 0), reverse=True)
                    top_article = articles[0]
                    
                    recommendations.append({
                        "title": top_article.get("title", "Unknown Title"),
                        "reason": f"Gap in '{pillar}'. Popular article for '{query}'.",
                        "url": top_article.get("url", "#"),
                        "score": 95 # High priority score for filling a gap
                    })
            else:
                logger.warning(f"RapidAPI Error for {pillar}: {response.status_code} {response.text}")
                error_text = response.text
                if "not subscribed" in error_text:
                    return {"recommendations": [], "error": "RapidAPI Error: You are not subscribed to the 'Medium2' API. Please visit RapidAPI and subscribe."}
                
        except Exception as e:
            logger.error(f"Exception fetching recommendations for {pillar}: {e}")
            continue

    return {"recommendations": recommendations, "coverage": gaps_report.get("coverage")}

def clear_user_data():
    """
    Resets the user's preference profile by deleting the feedback file.
    """
    try:
        if os.path.exists("feedback.json"):
            os.remove("feedback.json")
        logger.info("User data cleared (feedback.json removed).")
        return {"status": "success", "message": "User data cleared successfully."}
    except Exception as e:
        logger.error(f"Failed to clear data: {e}")
        return {"status": "error", "message": f"Failed to clear data: {str(e)}"}