import os
import sys
import json
import logging
from groq import Groq

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from env_utils import get_env_var

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def generate_image_prompts(script_text: str, topic: str) -> list[str]:
    """Use LLaMA to generate 3 highly descriptive DALL-E/Midjourney style prompts for the reel."""
    api_key = get_env_var("GROQ_API_KEY")
    model = get_env_var("LLM_MODEL") or "llama-3.3-70b-versatile"
    
    if not api_key:
        return ["Abstract tech background", "AI processor glowing", "Futuristic city"]

    client = Groq(api_key=api_key)
    
    prompt = f"""Based on this AI education script about '{topic}', generate 3 visual image prompts.
    
    Script: {script_text}
    
    Rules:
    - Each prompt should be a single paragraph of descriptive details.
    - Style: Cinematic, ultra-realistic, 8k, futuristic tech aesthetic, neon accents.
    - Prompt 1: For the HOOK (dramatic, attention-grabbing).
    - Prompt 2: For the CONCEPT (explanatory, clear visual of the tech).
    - Prompt 3: For the FUTURE/FACT (optimistic, advanced, high-tech).
    
    Output ONLY a JSON list of 3 strings. No other text."""

    try:
        completion = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )
        data = json.loads(completion.choices[0].message.content)
        return data.get("prompts", data.get("image_prompts", list(data.values())[0]))
    except Exception as e:
        logger.warning(f"Failed to generate prompts via LLM: {e}")
        return [f"Cinematic {topic} technology", f"AI working on {topic}", f"Futuristic {topic} future"]

if __name__ == "__main__":
    if os.path.exists("scripts/today_script.txt"):
        with open("scripts/today_script.txt", encoding="utf-8") as f:
            script = f.read()
        topic = ""
        if os.path.exists("research/today_topic.txt"):
            with open("research/today_topic.txt", encoding="utf-8") as f:
                topic = f.read().strip()
        
        prompts = generate_image_prompts(script, topic)
        os.makedirs("research", exist_ok=True)
        with open("research/image_prompts.json", "w", encoding="utf-8") as f:
            json.dump(prompts, f, indent=2)
        logger.info(f"Generated {len(prompts)} image prompts.")
    else:
        logger.error("No script found at scripts/today_script.txt")
