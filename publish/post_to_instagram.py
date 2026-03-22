import requests
import os
import time
import logging
from groq import Groq
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from env_utils import get_env_var

# Configure Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def generate_caption(script_path: str) -> str:
    """Use LLaMA (via Groq) to write an Instagram caption + hashtags from the script."""
    api_key = get_env_var("GROQ_API_KEY")
    base_url = get_env_var("LLM_API_BASE")
    model = get_env_var("LLM_MODEL") or "llama3-70b-8192"
    timeout = int(get_env_var("LLM_TIMEOUT") or "120")
    
    if not api_key:
        logger.error("GROQ_API_KEY not found in .env!")
        return ""

    with open(script_path, encoding="utf-8") as f:
        script = f.read()
    
    logger.info(f"Generating caption via LLaMA (Groq {model})...")
    
    # Only specify base_url if it's custom (to avoid 404 on official Groq)
    if base_url and "api.groq.com" not in base_url:
        logger.info(f"Using custom LLM_API_BASE: {base_url}")
        client = Groq(api_key=api_key, base_url=base_url)
    else:
        client = Groq(api_key=api_key)
    prompt = f"""Write an Instagram caption for this Reel script. 
            
Script: {script}

Rules:
- 1-2 punchy sentences that tease the content
- End with 3-5 relevant hashtags: #AI #ArtificialIntelligence #TechNews #AIDaily #LearnAI
- Max 150 characters before hashtags
- No emojis at the start

Output ONLY the caption text + hashtags."""

    completion = client.chat.completions.create(
        model=model, 
        messages=[{"role": "user", "content": prompt}],
        max_tokens=150,
        timeout=timeout
    )
    logger.info("Caption written successfully.")
    return completion.choices[0].message.content.strip()

def post_reel(video_url: str, caption: str) -> dict:
    """Post a Reel to Instagram via Graph API."""
    user_id = get_env_var("INSTAGRAM_USER_ID")
    token = get_env_var("INSTAGRAM_ACCESS_TOKEN")
    
    if not user_id or not token:
        logger.error("INSTAGRAM_USER_ID or INSTAGRAM_ACCESS_TOKEN not found in .env!")
        return {}

    base_url = f"https://graph.facebook.com/v19.0/{user_id}"
    
    logger.info("Step 1: Creating media container...")
    container_res = requests.post(f"{base_url}/media", params={
        "media_type": "REELS",
        "video_url": video_url,
        "caption": caption,
        "share_to_feed": "true",
        "access_token": token
    })
    container_res.raise_for_status()
    container_id = container_res.json()["id"]
    logger.info(f"Container created successfully. ID: {container_id}")
    
    logger.info("Step 2: Waiting for Instagram to process video...")
    for _ in range(12):
        time.sleep(10)
        status_res = requests.get(f"https://graph.facebook.com/v19.0/{container_id}", params={
            "fields": "status_code",
            "access_token": token
        })
        status_res.raise_for_status()
        status = status_res.json().get("status_code")
        logger.info(f"  Current processing status: {status}")
        if status == "FINISHED":
            break
        elif status == "ERROR":
            logger.error("Instagram video processing failed.")
            raise Exception("Instagram video processing failed")
    
    logger.info("Step 3: Publishing Reel...")
    publish_res = requests.post(f"{base_url}/media_publish", params={
        "creation_id": container_id,
        "access_token": token
    })
    publish_res.raise_for_status()
    result = publish_res.json()
    logger.info(f"Published! Post ID: {result['id']}")
    return result

if __name__ == "__main__":
    if not os.path.exists("publish"):
        os.makedirs("publish")
    if os.path.exists("upload/video_url.txt"):
        with open("upload/video_url.txt", encoding="utf-8") as f:
            video_url = f.read().strip()
        caption = generate_caption("scripts/approved_script.txt")
        if caption:
            post_reel(video_url, caption)
            logger.info("Reel published successfully! (transfer.sh will auto-delete in 14 days)")
    else:
        logger.error("No video_url.txt found in upload/ folder.")
