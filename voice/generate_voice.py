import asyncio
import os
import sys
import logging
import edge_tts

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from env_utils import get_env_var

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Slower rate = more words fit in 30+ seconds, gives a natural "storytelling" pace
VOICE = "en-US-GuyNeural"
RATE = "-5%"   # Slightly slower for engagement
PITCH = "+0Hz"

async def generate_voiceover_async(script_path: str, output_path: str):
    with open(script_path, "r", encoding="utf-8") as f:
        text = f.read()

    word_count = len(text.split())
    logger.info(f"Generating voiceover for {word_count} words (voice: {VOICE}, rate: {RATE})...")

    communicate = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH)
    await communicate.save(output_path)

    # Check file size to verify it was created
    if os.path.exists(output_path):
        size_kb = os.path.getsize(output_path) / 1024
        logger.info(f"Voiceover saved to {output_path} ({size_kb:.0f} KB)")
    else:
        logger.error(f"Failed to create voiceover at {output_path}")


def generate_voiceover(script_path: str, output_path: str):
    asyncio.run(generate_voiceover_async(script_path, output_path))


if __name__ == "__main__":
    if not os.path.exists("voice"):
        os.makedirs("voice")
    generate_voiceover("scripts/approved_script.txt", "voice/voiceover.mp3")
