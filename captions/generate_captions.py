import json
import os
import sys
import logging
import subprocess
import wave
import contextlib

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def get_audio_duration(audio_path: str) -> float:
    """Accurately get audio duration using ffprobe."""
    try:
        cmd = f'ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "{audio_path}"'
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        return float(result.stdout.strip())
    except Exception:
        # Fallback to wave if ffprobe fails (only works for WAV, so this is risky for MP3)
        return 0.0

def check_ffmpeg():
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)
        return True
    except (FileNotFoundError, subprocess.CalledProcessError):
        return False

def generate_word_timestamps_whisper(audio_path: str) -> list:
    import whisper
    logger.info("Syncing via Whisper (Turbo/Base)...")
    # Base model is usually enough for sync.
    model = whisper.load_model("base")
    result = model.transcribe(audio_path, word_timestamps=True, verbose=False)

    words = []
    for segment in result["segments"]:
        for word_info in segment.get("words", []):
            words.append({
                "word": word_info["word"].strip(),
                "start": round(word_info["start"], 3),
                "end": round(word_info["end"], 3)
            })
    return words

def normalize_timestamps(words: list, target_duration: float) -> list:
    """
    Crucial Fix: Stretch or shrink all timestamps so they perfectly fit 
     the actual audio duration. This fixes 'drifting' sync issues.
    """
    if not words or target_duration <= 0:
        return words
    
    actual_end = words[-1]["end"]
    ratio = target_duration / actual_end
    
    logger.info(f"Normalizing sync: Ratio {ratio:.4f} (Audio: {target_duration}s, Whisper: {actual_end}s)")
    
    for w in words:
        w["start"] = round(w["start"] * ratio, 3)
        w["end"] = round(w["end"] * ratio, 3)
        
    return words

def generate_captions(audio_path: str, script_path: str) -> list:
    words = []
    
    # 1. Get exact audio duration
    duration = get_audio_duration(audio_path)
    if duration == 0:
        logger.warning("Could not detect audio duration. Sync might be slightly off.")

    # 2. Try Whisper (Primary)
    if check_ffmpeg():
        try:
            words = generate_word_timestamps_whisper(audio_path)
            if words:
                logger.info("Whisper sync successful.")
                words = normalize_timestamps(words, duration)
                _save(words)
                return words
        except Exception as e:
            logger.error(f"Whisper failed: {e}")

    # 3. Fallback: Linear estimation (Improved)
    logger.warning("Falling back to Linear Estimation (Low Quality Sync)")
    with open(script_path, "r", encoding="utf-8") as f:
        text = f.read()
    
    raw_words = text.split()
    if duration > 0:
        # Divide total duration by word count
        step = duration / len(raw_words)
        for i, w in enumerate(raw_words):
            words.append({
                "word": w,
                "start": round(i * step, 3),
                "end": round((i + 1) * step, 3)
            })
    
    _save(words)
    return words

def _save(words: list):
    os.makedirs("captions", exist_ok=True)
    with open("captions/word_timestamps.json", "w", encoding="utf-8") as f:
        json.dump(words, f, indent=2)
    logger.info(f"Stored {len(words)} word timestamps.")

if __name__ == "__main__":
    generate_captions("voice/voiceover.mp3", "scripts/approved_script.txt")
