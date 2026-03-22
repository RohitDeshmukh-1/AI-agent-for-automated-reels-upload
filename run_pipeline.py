import subprocess
import sys
import os
import shutil
import json
import logging
from datetime import datetime

# Local Utilities
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from env_utils import get_env_var

# Logging Config
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class AIReelPipeline:
    def __init__(self):
        self.project_root = os.path.dirname(os.path.abspath(__file__))
        self.output_dir = os.path.join(self.project_root, "output")
        self.remotion_public = os.path.join(self.project_root, "video", "my-reel", "public")
        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(self.remotion_public, exist_ok=True)

    def _execute(self, cmd: str, label: str, allow_fail: bool = False):
        """Standard wrapper for subprocess execution."""
        logger.info(f"\n{'='*50}\n  {label}\n{'='*50}")
        
        full_cmd = cmd
        if cmd.endswith(".py"):
            full_cmd = f'"{sys.executable}" {cmd}'

        result = subprocess.run(full_cmd, shell=True)
        if result.returncode != 0:
            if allow_fail:
                logger.warning(f"SKIPPED: {label}")
                return False
            else:
                logger.error(f"FATAL: {label} failed!")
                sys.exit(1)
        return True

    def run_stage_1(self):
        """Research, Scripting, and Image Prompting."""
        self._execute("research/fetch_news.py", "1. Researching Topic & Analogy")
        self._execute("scripts/generate_script.py", "2. Generating Educational Script")
        self._execute("research/generate_image_prompts.py", "3. Generating Cinematic Image Prompts")

        # Display Summary
        topic = "N/A"
        if os.path.exists("research/today_topic.txt"):
            with open("research/today_topic.txt", encoding="utf-8") as f:
                topic = f.read().strip()
        
        logger.info(f"\n🚀 STAGE 1 READY: {topic}")
        logger.info("👉 Review the script in scripts/today_script.txt")
        logger.info("🖼️ Review image prompts in research/image_prompts.json")

    def run_stage_2(self):
        """Voice, Captions, and Rendering."""
        # 1. Voice & Captions
        self._execute("voice/generate_voice.py", "4. Generating Professional Voiceover")
        self._execute("captions/generate_captions.py", "5. Generating Word-Synchronized Captions")

        # 2. Sync to Remotion
        shutil.copy2("voice/voiceover.mp3", os.path.join(self.remotion_public, "voiceover.mp3"))
        
        topic = "AI Explained"
        if os.path.exists("research/today_topic.txt"):
            with open("research/today_topic.txt", encoding="utf-8") as f:
                topic = f.read().strip()
        
        with open(os.path.join(self.remotion_public, "topic.json"), "w", encoding="utf-8") as f:
            json.dump({"topic": topic}, f)
        
        logger.info("✅ Syncing assets to Remotion...")

        # 3. Render Vertical Video
        output_file = f"reel_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"
        final_path = os.path.join(self.output_dir, output_file)
        
        render_cmd = f"cd video\\my-reel && npx remotion render src/index.ts Reel ..\\..\\output\\{output_file} --codec=h264"
        self._execute(render_cmd, "6. Rendering Cinematic 9:16 Video")

        # 4. Final Verification
        if os.path.exists(final_path):
            size_mb = os.path.getsize(final_path) / (1024 * 1024)
            logger.info(f"\n🎉 VIDEO COMPLETE: {final_path} ({size_mb:.1f} MB)")
            # Copy to "latest" link
            shutil.copy2(final_path, os.path.join(self.output_dir, "reel.mp4"))
        else:
            logger.error("❌ Rendering failed!")
            sys.exit(1)

        # 5. Upload & Post (Non-critical)
        res = self._execute("upload/upload_to_transfer_sh.py", "7. Uploading Vertical Asset", allow_fail=True)
        if res and get_env_var("INSTAGRAM_USER_ID") != "...":
            self._execute("publish/post_to_instagram.py", "8. Publishing to Instagram", allow_fail=True)

if __name__ == "__main__":
    pipeline = AIReelPipeline()
    
    if "--from-voice" in sys.argv:
        pipeline.run_stage_2()
    else:
        pipeline.run_stage_1()
        logger.info("\n➡️ To finalize the video, run: python run_pipeline.py --from-voice")
