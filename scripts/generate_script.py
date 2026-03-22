import os
import logging
from groq import Groq
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from env_utils import get_env_var

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

SCRIPT_PROMPT = """You are the #1 viral AI education creator on Instagram. You make complex AI concepts feel like insider knowledge that everyone needs to hear.

Write a 45-60 second educational Reel script (130-170 words) that TEACHES this AI topic:

{story}

STRUCTURE (follow this exactly):

**HOOK (first 3 seconds):**
- One punchy line that makes people STOP scrolling.
- Use a bold claim, a shocking question, or a mind-blowing stat.
- Examples: "This one AI concept is behind every chatbot you've ever used.", "Nobody's talking about this, but it's about to change everything."
- NEVER start with "Today", "I", "We", "So", "Hey", "Did you know", or "Have you ever".

**THE CONCEPT (next 15 seconds):**
- Give the simplest possible explanation using a vivid ANALOGY.
- "Think of it like..." / "Imagine if..." / "It's basically like..."
- Make it visual and concrete, not abstract.

**WHY IT MATTERS (next 15 seconds):**
- Connect it to something the viewer cares about — jobs, money, daily life, the future.
- Use specific examples: company names, product names, real use cases.
- Build urgency: "This is already happening" / "Companies are using this right now"

**THE KICKER + CTA (last 5 seconds):**
- One mind-blowing final fact or prediction.
- End with: "Follow @routineovermood for your daily AI lesson" or "Save this for later — you'll need it."

STYLE RULES:
- Speak like a smart friend explaining something cool at a coffee shop.
- Short, punchy sentences. Max 15 words per sentence.
- Use conversational bridges: "Here's the thing...", "But here's where it gets wild...", "And the crazy part?"
- Zero jargon unless you immediately explain it with an analogy.
- No lists, no "firstly/secondly", no filler.
- Plain narration only — no [B-ROLL], no stage directions.

Output ONLY the script text. Nothing else."""


def _get_groq_client():
    api_key = get_env_var("GROQ_API_KEY")
    base_url = get_env_var("LLM_API_BASE")
    if not api_key:
        logger.error("GROQ_API_KEY not found!")
        return None
    if base_url and "api.groq.com" not in base_url:
        return Groq(api_key=api_key, base_url=base_url)
    return Groq(api_key=api_key)


def generate_script(story: str) -> str:
    model = get_env_var("LLM_MODEL") or "llama-3.3-70b-versatile"
    timeout = int(get_env_var("LLM_TIMEOUT") or "120")
    client = _get_groq_client()
    if not client:
        return ""

    logger.info(f"Generating educational script using LLaMA ({model})...")
    completion = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": SCRIPT_PROMPT.format(story=story)}],
        max_tokens=500,
        temperature=0.85,
        timeout=timeout
    )
    script = completion.choices[0].message.content.strip()
    word_count = len(script.split())
    logger.info(f"Script generated: {word_count} words")

    # Auto-expand if too short
    if word_count < 110:
        logger.warning(f"Script is only {word_count} words — expanding...")
        completion = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "user", "content": SCRIPT_PROMPT.format(story=story)},
                {"role": "assistant", "content": script},
                {"role": "user", "content": "This script is too short for a 45-second reel. Expand it to 140-160 words. Add more detail to the analogy and the 'why it matters' section. Keep the same hook energy. Output ONLY the expanded script."}
            ],
            max_tokens=500,
            temperature=0.85,
            timeout=timeout
        )
        script = completion.choices[0].message.content.strip()
        logger.info(f"Expanded to {len(script.split())} words")

    return script


if __name__ == "__main__":
    os.makedirs("scripts", exist_ok=True)
    if os.path.exists("research/today_story.txt"):
        with open("research/today_story.txt", encoding="utf-8") as f:
            story = f.read()
        script = generate_script(story)
        if script:
            with open("scripts/today_script.txt", "w", encoding="utf-8") as f:
                f.write(script)
            print(f"\n{'='*50}")
            print("SCRIPT PREVIEW:")
            print(f"{'='*50}")
            print(script)
            print(f"\nWord count: {len(script.split())}")
        else:
            logger.error("Script generation failed.")
    else:
        logger.error("research/today_story.txt not found.")
