import requests
import os
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def upload_to_transfer_sh(local_path: str) -> str:
    """Upload to transfer.sh (primary)."""
    filename = f"reel_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"
    logger.info(f"Trying transfer.sh...")
    try:
        with open(local_path, "rb") as f:
            response = requests.put(
                f"https://transfer.sh/{filename}",
                data=f,
                headers={"Max-Days": "14"},
                timeout=120
            )
        if response.status_code == 200:
            url = response.text.strip()
            logger.info(f"transfer.sh upload successful: {url}")
            return url
    except Exception as e:
        logger.warning(f"transfer.sh failed: {e}")
    return ""

def upload_to_0x0(local_path: str) -> str:
    """Upload to 0x0.st (fallback 1, free, no signup)."""
    logger.info(f"Trying 0x0.st...")
    try:
        with open(local_path, "rb") as f:
            response = requests.post(
                "https://0x0.st",
                files={"file": f},
                timeout=120
            )
        if response.status_code == 200:
            url = response.text.strip()
            logger.info(f"0x0.st upload successful: {url}")
            return url
    except Exception as e:
        logger.warning(f"0x0.st failed: {e}")
    return ""

def upload_to_fileio(local_path: str) -> str:
    """Upload to file.io (fallback 2, free, auto-deletes after download)."""
    logger.info(f"Trying file.io...")
    try:
        with open(local_path, "rb") as f:
            response = requests.post(
                "https://file.io",
                files={"file": f},
                data={"expires": "14d"},
                timeout=120
            )
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                url = data["link"]
                logger.info(f"file.io upload successful: {url}")
                return url
    except Exception as e:
        logger.warning(f"file.io failed: {e}")
    return ""

def upload_video(local_path: str) -> str:
    """Try multiple free upload services with automatic fallback."""
    if not os.path.exists(local_path):
        logger.error(f"File not found: {local_path}")
        return ""

    file_size_mb = os.path.getsize(local_path) / (1024 * 1024)
    logger.info(f"Uploading {local_path} ({file_size_mb:.1f} MB)...")

    # Try each service in order
    for uploader in [upload_to_transfer_sh, upload_to_0x0, upload_to_fileio]:
        url = uploader(local_path)
        if url:
            return url

    logger.error("All upload services failed!")
    return ""

if __name__ == "__main__":
    os.makedirs("upload", exist_ok=True)

    if os.path.exists("output/reel.mp4"):
        url = upload_video("output/reel.mp4")
        if url:
            with open("upload/video_url.txt", "w", encoding="utf-8") as f:
                f.write(url)
            logger.info(f"Video URL saved to upload/video_url.txt")
        else:
            logger.error("Failed to upload video to any service.")
    else:
        logger.error("output/reel.mp4 not found.")
