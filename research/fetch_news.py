import os
import sys
import logging

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from env_utils import get_env_var
from groq import Groq

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

TOPICS_FILE = os.path.join(os.path.dirname(__file__), "topics.txt")


def get_next_topic() -> tuple[str, str]:
    """Read topics.txt and return the next un-done topic (name, description)."""
    with open(TOPICS_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()

    for line in lines:
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("[DONE]"):
            continue
        if "|" in line:
            name, desc = line.split("|", 1)
            return name.strip(), desc.strip()
    return "", ""


def mark_topic_done(topic_name: str):
    """Mark a topic as [DONE] in the file."""
    with open(TOPICS_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()

    with open(TOPICS_FILE, "w", encoding="utf-8") as f:
        for line in lines:
            stripped = line.strip()
            if stripped and not stripped.startswith("#") and not stripped.startswith("[DONE]"):
                if "|" in stripped:
                    name = stripped.split("|")[0].strip()
                    if name == topic_name:
                        f.write(f"[DONE] {line.rstrip()}\n")
                        continue
            f.write(line)


def research_topic(topic_name: str, topic_desc: str) -> str:
    """Use LLaMA to deeply research the topic for an educational reel."""
    api_key = get_env_var("GROQ_API_KEY")
    model = get_env_var("LLM_MODEL") or "llama-3.3-70b-versatile"
    timeout = int(get_env_var("LLM_TIMEOUT") or "120")
    base_url = get_env_var("LLM_API_BASE")

    if not api_key:
        logger.error("GROQ_API_KEY missing!")
        return ""

    if base_url and "api.groq.com" not in base_url:
        client = Groq(api_key=api_key, base_url=base_url)
    else:
        client = Groq(api_key=api_key)

    prompt = f"""You are an AI education researcher preparing material for a viral Instagram Reel.

Topic: {topic_name}
Context: {topic_desc}

Research this topic and provide:
1. SIMPLE_DEFINITION: One sentence a 15-year-old would understand
2. REAL_WORLD_ANALOGY: A vivid, everyday analogy (like comparing APIs to a waiter in a restaurant)
3. WHY_IT_MATTERS: One sentence on why this matters RIGHT NOW in 2025/2026
4. MIND_BLOWING_FACT: One surprising stat or fact about this topic
5. EXAMPLE: One concrete, real-world example of this in action

Keep each section to 1-2 sentences max. Be specific, not generic."""

    logger.info(f"Researching topic: {topic_name}")
    completion = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=500,
        timeout=timeout
    )
    research = completion.choices[0].message.content
    logger.info("Research complete.")
    return research


if __name__ == "__main__":
    os.makedirs("research", exist_ok=True)

    topic_name, topic_desc = get_next_topic()
    if not topic_name:
        logger.error("No more topics in the queue! Add more to research/topics.txt")
        sys.exit(1)

    logger.info(f"Next topic: {topic_name}")
    research = research_topic(topic_name, topic_desc)

    # Save for the script writer
    with open("research/today_story.txt", "w", encoding="utf-8") as f:
        f.write(f"TOPIC: {topic_name}\n\n{research}")

    # Save topic name separately for the video template
    with open("research/today_topic.txt", "w", encoding="utf-8") as f:
        f.write(topic_name)

    # Mark it done
    mark_topic_done(topic_name)
    logger.info(f"Topic '{topic_name}' researched and marked as done.")
