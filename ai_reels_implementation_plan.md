# AI Reels Automation — Implementation Plan
**Goal:** Fully automated pipeline that researches daily AI news, writes a 30–45 sec script, generates a voiceover, renders a vertical 9:16 Reel, and posts it to Instagram. Your only job: approve or reject the script.

**Target cost: $0–$5/month**

---

## Cost Breakdown (Free Tier Summary)

| Tool | Purpose | Free Tier |
|---|---|---|
| n8n (self-hosted) | Orchestration | Free forever |
| Claude API / OpenAI | Research + script | ~$0.01–0.05/video |
| ElevenLabs | Voiceover | 10,000 chars/month free |
| Remotion | Video render | Free (open source) |
| Cloudflare R2 | Video hosting for API | 10 GB free |
| Instagram Graph API | Publishing | Free |
| Railway / Render | Host n8n + scripts | Free tier available |
| Whisper (local) | Auto-captions | Free (runs locally) |

> **Realistic monthly cost at 1 Reel/day:** ~$1–3 (mostly LLM API calls). At 30 videos/month, each script is ~150 tokens in + ~100 tokens out ≈ fractions of a cent per video.

---

## Phase 1 — Accounts & Prerequisites
**Time: ~2 hours | Cost: $0**

### Step 1.1 — Instagram Business/Creator Account
1. Go to Instagram Settings → Account → Switch to Professional Account
2. Choose **Creator** (easier for individuals) or **Business**
3. Connect to a **Facebook Page** (required for Graph API access — create a dummy page if needed)
4. Note down your **Instagram User ID** (find it at `graph.facebook.com/me?access_token=YOUR_TOKEN`)

### Step 1.2 — Meta Developer App
1. Go to [developers.facebook.com](https://developers.facebook.com) → Create App
2. Choose **Business** app type
3. Add the **Instagram Graph API** product
4. Under Permissions, request: `instagram_basic`, `instagram_content_publish`, `pages_read_engagement`
5. Generate a **long-lived User Access Token** (valid 60 days — you'll need to refresh it or automate this)
6. Save: `INSTAGRAM_USER_ID`, `INSTAGRAM_ACCESS_TOKEN`

### Step 1.3 — API Keys to Collect
- **Anthropic Claude API** → [console.anthropic.com](https://console.anthropic.com) (or OpenAI if preferred)
- **ElevenLabs API** → [elevenlabs.io](https://elevenlabs.io) — free account gives 10k chars/month
- **Cloudflare R2** → [cloudflare.com](https://cloudflare.com) — free 10GB storage + free egress
- **NewsAPI** → [newsapi.org](https://newsapi.org) — free 100 requests/day (enough for daily research)

---

## Phase 2 — Local Dev Environment
**Time: ~1 hour | Cost: $0**

### Step 2.1 — Install Core Tools
```bash
# Node.js (for Remotion)
brew install node       # macOS
# or: https://nodejs.org

# Python 3.10+ (for scripts + Whisper)
brew install python

# FFmpeg (for video stitching)
brew install ffmpeg

# Whisper (for auto-captions)
pip install openai-whisper

# Remotion
npx create-video@latest my-reel --template blank
cd my-reel
npm install
```

### Step 2.2 — Project Folder Structure
```
ai-reels/
├── research/
│   └── fetch_news.py          # Scrapes AI news daily
├── scripts/
│   └── generate_script.py     # Calls Claude API
├── voice/
│   └── generate_voice.py      # Calls ElevenLabs
├── captions/
│   └── generate_captions.py   # Runs Whisper locally
├── video/
│   └── my-reel/               # Remotion project
│       ├── src/
│       │   ├── Root.tsx
│       │   └── Reel.tsx        # Your video template
│       └── package.json
├── upload/
│   └── upload_to_r2.py        # Uploads final MP4 to Cloudflare R2
├── publish/
│   └── post_to_instagram.py   # Calls Instagram Graph API
├── review/
│   └── review_server.py       # Simple local web UI for your approval step
├── .env                       # All API keys
└── run_pipeline.py            # Master orchestrator script
```

### Step 2.3 — Environment Variables
Create a `.env` file:
```env
ANTHROPIC_API_KEY=sk-ant-...
ELEVENLABS_API_KEY=...
ELEVENLABS_VOICE_ID=...
NEWS_API_KEY=...
INSTAGRAM_USER_ID=...
INSTAGRAM_ACCESS_TOKEN=...
R2_ACCOUNT_ID=...
R2_ACCESS_KEY_ID=...
R2_SECRET_ACCESS_KEY=...
R2_BUCKET_NAME=ai-reels
R2_PUBLIC_URL=https://pub-xxx.r2.dev
```

---

## Phase 3 — Research Agent
**Time: ~1 hour | Cost: Free (NewsAPI free tier)**

### Step 3.1 — `research/fetch_news.py`
This script fetches today's top AI stories and summarizes them into one key insight.

```python
import requests
import os
from anthropic import Anthropic

def fetch_ai_news():
    """Fetch top AI news from the past 24 hours."""
    url = "https://newsapi.org/v2/everything"
    params = {
        "q": "artificial intelligence OR LLM OR OpenAI OR Anthropic OR machine learning",
        "sortBy": "publishedAt",
        "pageSize": 10,
        "language": "en",
        "apiKey": os.getenv("NEWS_API_KEY"),
        "from": (datetime.now() - timedelta(hours=24)).isoformat()
    }
    response = requests.get(url, params=params)
    articles = response.json().get("articles", [])
    return "\n\n".join([
        f"Title: {a['title']}\nSummary: {a['description']}"
        for a in articles[:5] if a['description']
    ])

def pick_best_story(news_text):
    """Ask Claude to pick the most interesting story for a Reel."""
    client = Anthropic()
    message = client.messages.create(
        model="claude-haiku-4-5-20251001",  # Cheapest model — good enough for research
        max_tokens=300,
        messages=[{
            "role": "user",
            "content": f"""You are a social media editor for an AI education channel.
            
Here are today's top AI news stories:

{news_text}

Pick the single MOST interesting story for a 30-second Instagram Reel aimed at curious non-technical people. 
Return ONLY:
- HEADLINE: (one line)
- KEY_FACT: (the most surprising or important detail)
- WHY_IT_MATTERS: (one sentence, plain English)"""
        }]
    )
    return message.content[0].text

if __name__ == "__main__":
    from datetime import datetime, timedelta
    news = fetch_ai_news()
    story = pick_best_story(news)
    print(story)
    # Save to file for next step
    with open("research/today_story.txt", "w") as f:
        f.write(story)
```

**Alternative free research sources (no API key needed):**
- Scrape [huggingface.co/papers](https://huggingface.co/papers) (daily AI papers)
- RSS feed: `https://news.google.com/rss/search?q=artificial+intelligence`
- Scrape [tldr.tech/ai](https://tldr.tech/ai) newsletter

---

## Phase 4 — Script Writing Agent
**Time: ~1 hour | Cost: ~$0.002/video**

### Step 4.1 — `scripts/generate_script.py`

```python
import os
from anthropic import Anthropic

SCRIPT_PROMPT = """You are a viral Instagram Reels scriptwriter specializing in AI education.

Write a 30-45 second script (80-100 words MAX) for a Reel based on this story:

{story}

STRICT RULES:
1. First line = HOOK. Must create curiosity or shock. Start with a bold claim, not "Today we're talking about..."
   Good hooks: "This AI just learned to do something humans can't.", "OpenAI changed everything yesterday."
2. One main idea only. No lists. No "firstly/secondly".  
3. Explain it like you're texting a smart friend.
4. End with a single CTA: "Follow for daily AI updates" or "Comment what you think below"
5. Format as plain narration — no stage directions, no [B-ROLL], no scene notes.
6. Do NOT start with "I", "We", or the word "Today".

Output ONLY the script text. Nothing else."""

def generate_script(story: str) -> str:
    client = Anthropic()
    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=200,
        messages=[{
            "role": "user",
            "content": SCRIPT_PROMPT.format(story=story)
        }]
    )
    return message.content[0].text.strip()

if __name__ == "__main__":
    with open("research/today_story.txt") as f:
        story = f.read()
    script = generate_script(story)
    with open("scripts/today_script.txt", "w") as f:
        f.write(script)
    print("Script written:\n")
    print(script)
```

---

## Phase 5 — Your Review Interface
**Time: ~1 hour | Cost: $0**

This is a dead-simple local web page that shows you the script and lets you approve, edit, or reject it.

### Step 5.1 — `review/review_server.py`

```python
from flask import Flask, request, render_template_string, redirect
import subprocess, os

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head>
  <title>Review Today's Reel Script</title>
  <style>
    body { font-family: sans-serif; max-width: 600px; margin: 60px auto; padding: 20px; }
    textarea { width: 100%; height: 200px; font-size: 16px; padding: 12px; }
    button { padding: 12px 24px; font-size: 16px; margin: 8px; cursor: pointer; }
    .approve { background: #22c55e; color: white; border: none; border-radius: 6px; }
    .reject  { background: #ef4444; color: white; border: none; border-radius: 6px; }
    .word-count { color: #666; font-size: 14px; margin-top: 4px; }
  </style>
</head>
<body>
  <h2>Today's AI Reel Script</h2>
  <p class="word-count">Word count: {{ script.split()|length }} words</p>
  <form method="POST" action="/submit">
    <textarea name="script" oninput="document.querySelector('.word-count').textContent = 'Word count: ' + this.value.trim().split(/\s+/).length + ' words'">{{ script }}</textarea>
    <br>
    <button type="submit" name="action" value="approve" class="approve">Approve & Generate Reel</button>
    <button type="submit" name="action" value="reject" class="reject">Reject (regenerate)</button>
  </form>
</body>
</html>
"""

@app.route("/")
def index():
    with open("scripts/today_script.txt") as f:
        script = f.read()
    return render_template_string(HTML, script=script)

@app.route("/submit", methods=["POST"])
def submit():
    action = request.form["action"]
    script = request.form["script"]
    if action == "approve":
        with open("scripts/approved_script.txt", "w") as f:
            f.write(script)
        # Trigger next steps
        subprocess.Popen(["python", "run_pipeline.py", "--from-voice"])
        return "<h2>Approved! Reel is being generated...</h2><p>Check your terminal for progress.</p>"
    else:
        # Regenerate
        subprocess.Popen(["python", "scripts/generate_script.py"])
        return redirect("/")

if __name__ == "__main__":
    app.run(port=5000, debug=True)
```

**To use:** Run `python review/review_server.py`, open `http://localhost:5000`, review the script, click Approve.

---

## Phase 6 — Voiceover Agent
**Time: ~30 min | Cost: Free up to 10k chars/month**

### Step 6.1 — `voice/generate_voice.py`

```python
import os
import requests

def generate_voiceover(script_path: str, output_path: str):
    with open(script_path) as f:
        text = f.read()
    
    voice_id = os.getenv("ELEVENLABS_VOICE_ID")
    api_key = os.getenv("ELEVENLABS_API_KEY")
    
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    headers = {
        "xi-api-key": api_key,
        "Content-Type": "application/json"
    }
    payload = {
        "text": text,
        "model_id": "eleven_monolingual_v1",
        "voice_settings": {
            "stability": 0.5,
            "similarity_boost": 0.8,
            "style": 0.3,
            "use_speaker_boost": True
        }
    }
    response = requests.post(url, json=payload, headers=headers)
    with open(output_path, "wb") as f:
        f.write(response.content)
    print(f"Voiceover saved to {output_path}")

if __name__ == "__main__":
    generate_voiceover("scripts/approved_script.txt", "voice/voiceover.mp3")
```

**Free alternatives if you exceed ElevenLabs free tier:**
- **OpenAI TTS** — `tts-1` model, ~$0.015/1k chars (~$0.001/video)
- **Coqui TTS** — 100% free, runs locally: `pip install TTS`
- **Edge TTS** (Microsoft) — completely free, runs locally: `pip install edge-tts`

---

## Phase 7 — Auto-Captions with Whisper
**Time: ~45 min | Cost: $0 (runs locally)**

### Step 7.1 — `captions/generate_captions.py`

```python
import whisper
import json

def generate_word_timestamps(audio_path: str) -> list:
    """Returns list of {word, start, end} dicts."""
    model = whisper.load_model("base")  # Use "tiny" for speed, "small" for accuracy
    result = model.transcribe(audio_path, word_timestamps=True)
    
    words = []
    for segment in result["segments"]:
        for word_info in segment.get("words", []):
            words.append({
                "word": word_info["word"].strip(),
                "start": word_info["start"],
                "end": word_info["end"]
            })
    
    with open("captions/word_timestamps.json", "w") as f:
        json.dump(words, f, indent=2)
    
    print(f"Generated {len(words)} word timestamps")
    return words

if __name__ == "__main__":
    generate_word_timestamps("voice/voiceover.mp3")
```

---

## Phase 8 — Video Rendering with Remotion
**Time: ~3 hours | Cost: $0**

### Step 8.1 — Remotion Reel Template

This is a 9:16 vertical React component. Edit `my-reel/src/Reel.tsx`:

```tsx
import { AbsoluteFill, useCurrentFrame, useVideoConfig, Audio, staticFile } from "remotion";
import wordTimestamps from "../../captions/word_timestamps.json";

// Configuration — change these to match your brand
const BG_COLOR = "#0f0f0f";
const ACCENT_COLOR = "#a855f7";  // Purple — change to your brand color
const FONT_SIZE = 52;

export const Reel: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const currentTime = frame / fps;

  // Find the current word being spoken
  const currentWordIndex = wordTimestamps.findIndex(
    (w) => currentTime >= w.start && currentTime <= w.end
  );

  return (
    <AbsoluteFill style={{ backgroundColor: BG_COLOR }}>
      {/* Audio track */}
      <Audio src={staticFile("voiceover.mp3")} />

      {/* Background gradient accent */}
      <AbsoluteFill style={{
        background: `radial-gradient(ellipse at 50% 80%, ${ACCENT_COLOR}22 0%, transparent 70%)`,
      }} />

      {/* Word-by-word caption display */}
      <AbsoluteFill style={{
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        alignItems: "center",
        padding: "80px 60px",
      }}>
        <div style={{
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "center",
          gap: "12px",
          textAlign: "center",
        }}>
          {wordTimestamps.map((wordObj, i) => {
            const isCurrent = i === currentWordIndex;
            const isPast = currentTime > wordObj.end;
            return (
              <span
                key={i}
                style={{
                  fontSize: FONT_SIZE,
                  fontWeight: 800,
                  fontFamily: "Arial Black, sans-serif",
                  color: isCurrent ? ACCENT_COLOR : isPast ? "#ffffff88" : "#ffffff44",
                  transform: isCurrent ? "scale(1.1)" : "scale(1)",
                  transition: "all 0.1s ease",
                  lineHeight: 1.2,
                }}
              >
                {wordObj.word}
              </span>
            );
          })}
        </div>
      </AbsoluteFill>

      {/* Channel handle watermark */}
      <AbsoluteFill style={{
        justifyContent: "flex-end",
        alignItems: "center",
        paddingBottom: 60,
      }}>
        <span style={{
          color: "#ffffff66",
          fontSize: 28,
          fontFamily: "Arial, sans-serif",
        }}>
          @youraccount
        </span>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
```

### Step 8.2 — Root.tsx

```tsx
import { Composition } from "remotion";
import { Reel } from "./Reel";
import wordTimestamps from "../../captions/word_timestamps.json";

const lastWord = wordTimestamps[wordTimestamps.length - 1];
const durationInSeconds = lastWord ? lastWord.end + 1.5 : 40;

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="Reel"
      component={Reel}
      durationInFrames={Math.ceil(durationInSeconds * 30)}
      fps={30}
      width={1080}
      height={1920}
    />
  );
};
```

### Step 8.3 — Render Command

```bash
# Copy assets into Remotion public folder first
cp voice/voiceover.mp3 my-reel/public/voiceover.mp3

# Render the video
cd my-reel
npx remotion render Reel ../output/reel.mp4 --codec=h264

# Back to root
cd ..
```

---

## Phase 9 — Upload to Cloudflare R2
**Time: ~30 min | Cost: Free up to 10GB**

Instagram's Graph API requires the video to be at a **public HTTPS URL** before you can post it. Cloudflare R2 gives you free public hosting.

### Step 9.1 — Setup R2
1. Go to [cloudflare.com](https://cloudflare.com) → R2 → Create Bucket → name it `ai-reels`
2. Under Bucket Settings → Enable **Public Access** → note the public URL
3. Create an **API Token** with R2 edit permissions

### Step 9.2 — `upload/upload_to_r2.py`

```python
import boto3
import os
from datetime import datetime

def upload_to_r2(local_path: str) -> str:
    """Upload video to Cloudflare R2 and return public URL."""
    s3 = boto3.client(
        "s3",
        endpoint_url=f"https://{os.getenv('R2_ACCOUNT_ID')}.r2.cloudflarestorage.com",
        aws_access_key_id=os.getenv("R2_ACCESS_KEY_ID"),
        aws_secret_access_key=os.getenv("R2_SECRET_ACCESS_KEY"),
        region_name="auto",
    )
    
    filename = f"reel_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"
    bucket = os.getenv("R2_BUCKET_NAME")
    
    s3.upload_file(
        local_path,
        bucket,
        filename,
        ExtraArgs={"ContentType": "video/mp4"}
    )
    
    public_url = f"{os.getenv('R2_PUBLIC_URL')}/{filename}"
    print(f"Uploaded to: {public_url}")
    return public_url

if __name__ == "__main__":
    url = upload_to_r2("output/reel.mp4")
    with open("upload/video_url.txt", "w") as f:
        f.write(url)
```

---

## Phase 10 — Post to Instagram
**Time: ~1 hour | Cost: $0**

### Step 10.1 — `publish/post_to_instagram.py`

```python
import requests
import os
import time

def generate_caption(script_path: str) -> str:
    """Use Claude to write an Instagram caption + hashtags from the script."""
    from anthropic import Anthropic
    with open(script_path) as f:
        script = f.read()
    client = Anthropic()
    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=150,
        messages=[{
            "role": "user",
            "content": f"""Write an Instagram caption for this Reel script. 
            
Script: {script}

Rules:
- 1-2 punchy sentences that tease the content
- End with 3-5 relevant hashtags: #AI #ArtificialIntelligence #TechNews #AIDaily #LearnAI
- Max 150 characters before hashtags
- No emojis at the start

Output ONLY the caption text + hashtags."""
        }]
    )
    return message.content[0].text.strip()

def post_reel(video_url: str, caption: str) -> dict:
    """Post a Reel to Instagram via Graph API."""
    user_id = os.getenv("INSTAGRAM_USER_ID")
    token = os.getenv("INSTAGRAM_ACCESS_TOKEN")
    base_url = f"https://graph.facebook.com/v19.0/{user_id}"
    
    # Step 1: Create media container
    print("Creating media container...")
    container_res = requests.post(f"{base_url}/media", params={
        "media_type": "REELS",
        "video_url": video_url,
        "caption": caption,
        "share_to_feed": "true",
        "access_token": token
    })
    container_res.raise_for_status()
    container_id = container_res.json()["id"]
    print(f"Container created: {container_id}")
    
    # Step 2: Wait for video to process (Instagram needs ~30-60 seconds)
    print("Waiting for Instagram to process video...")
    for _ in range(12):  # Check every 10 sec for 2 minutes
        time.sleep(10)
        status_res = requests.get(f"https://graph.facebook.com/v19.0/{container_id}", params={
            "fields": "status_code",
            "access_token": token
        })
        status = status_res.json().get("status_code")
        print(f"  Status: {status}")
        if status == "FINISHED":
            break
        elif status == "ERROR":
            raise Exception("Instagram video processing failed")
    
    # Step 3: Publish
    print("Publishing Reel...")
    publish_res = requests.post(f"{base_url}/media_publish", params={
        "creation_id": container_id,
        "access_token": token
    })
    publish_res.raise_for_status()
    result = publish_res.json()
    print(f"Published! Post ID: {result['id']}")
    return result

if __name__ == "__main__":
    with open("upload/video_url.txt") as f:
        video_url = f.read().strip()
    caption = generate_caption("scripts/approved_script.txt")
    print(f"Caption: {caption}\n")
    post_reel(video_url, caption)
```

---

## Phase 11 — Master Pipeline + Scheduling
**Time: ~1 hour | Cost: $0**

### Step 11.1 — `run_pipeline.py`

```python
import subprocess
import sys
import os
from dotenv import load_dotenv

load_dotenv()

def run(cmd: str, label: str):
    print(f"\n{'='*50}")
    print(f"  {label}")
    print(f"{'='*50}")
    result = subprocess.run(cmd, shell=True)
    if result.returncode != 0:
        print(f"FAILED: {label}")
        sys.exit(1)

def run_full_pipeline():
    run("python research/fetch_news.py", "Step 1: Fetching AI news")
    run("python scripts/generate_script.py", "Step 2: Writing script")
    print("\n Script ready! Open http://localhost:5000 to review.")
    print(" Run: python review/review_server.py")
    print(" Then approve the script to continue.\n")

def run_from_voice():
    """Called automatically after script approval."""
    run("python voice/generate_voice.py", "Step 3: Generating voiceover")
    run("python captions/generate_captions.py", "Step 4: Generating captions")
    run("cp voice/voiceover.mp3 video/my-reel/public/voiceover.mp3", "Copying audio to Remotion")
    run("cd video/my-reel && npx remotion render Reel ../../output/reel.mp4 --codec=h264", "Step 5: Rendering video")
    run("python upload/upload_to_r2.py", "Step 6: Uploading to R2")
    run("python publish/post_to_instagram.py", "Step 7: Posting to Instagram")
    print("\n Done! Your Reel has been posted to Instagram.")

if __name__ == "__main__":
    if "--from-voice" in sys.argv:
        run_from_voice()
    else:
        run_full_pipeline()
```

### Step 11.2 — Daily Schedule with Cron (Free)

```bash
# Open crontab
crontab -e

# Run pipeline every day at 8:00 AM
0 8 * * * cd /path/to/ai-reels && python run_pipeline.py >> logs/pipeline.log 2>&1
```

**Note:** This runs research + script generation automatically at 8am. You then open `localhost:5000` to review and click approve at your leisure.

---

## Phase 12 — Keeping It Truly Free

### Instagram Token Refresh (Important!)
Long-lived tokens expire in 60 days. Add this to your cron to auto-refresh:

```python
# add to a refresh_token.py script
import requests, os

def refresh_token():
    token = os.getenv("INSTAGRAM_ACCESS_TOKEN")
    res = requests.get(
        "https://graph.facebook.com/v19.0/oauth/access_token",
        params={
            "grant_type": "ig_refresh_token",
            "access_token": token
        }
    )
    new_token = res.json()["access_token"]
    # Update your .env file here
    print(f"Token refreshed: {new_token[:20]}...")
```

```bash
# Add to crontab — refresh every 30 days
0 9 1,15 * * cd /path/to/ai-reels && python refresh_token.py
```

### Cost-Cutting Swaps

| If you exceed free tier | Swap to | Cost |
|---|---|---|
| ElevenLabs (10k chars) | Edge TTS (Microsoft, free, local) | $0 |
| Claude API ($) | Ollama + LLaMA 3 (local) | $0 |
| Cloudflare R2 (10GB) | Keep deleting old videos from R2 | $0 |
| Railway hosting | Run locally on your laptop | $0 |

---

## Quick Start Checklist

```
[ ] Phase 1 — Switch Instagram to Creator, create Meta App, collect tokens
[ ] Phase 1 — Get Claude API key, ElevenLabs key, NewsAPI key, set up R2
[ ] Phase 2 — Install Node, Python, FFmpeg, Whisper, Remotion
[ ] Phase 2 — Create folder structure, add .env file
[ ] Phase 3 — Test fetch_news.py, verify it prints a story
[ ] Phase 4 — Test generate_script.py, verify script is ~90 words with a hook
[ ] Phase 5 — Test review server at localhost:5000
[ ] Phase 6 — Test generate_voice.py, verify voiceover.mp3 plays
[ ] Phase 7 — Test generate_captions.py, verify word_timestamps.json
[ ] Phase 8 — Test Remotion render, verify 9:16 MP4 output
[ ] Phase 9 — Test R2 upload, verify public URL works in browser
[ ] Phase 10 — Test post_to_instagram.py with a test video
[ ] Phase 11 — Set up crontab for 8am daily trigger
[ ] Done — review a real Reel and post your first automated video!
```

---

## Troubleshooting

**Instagram API returns 400 on publish:**
- Make sure your account is switched to Creator or Business
- Verify the Facebook Page is connected
- Check that `video_url` is publicly accessible (paste it in an incognito browser tab)

**Remotion render is slow:**
- Add `--concurrency=1` flag on low-RAM machines
- Use `--frames=0-30` to render just the first second for testing

**Whisper is slow:**
- Use `whisper.load_model("tiny")` for faster (slightly less accurate) captions
- Or use OpenAI's Whisper API: $0.006/min ≈ $0.003 per 30s video

**ElevenLabs free tier runs out:**
- Switch to Edge TTS: `pip install edge-tts`
- Usage: `edge-tts --voice en-US-GuyNeural --text "Your script" --write-media voice/voiceover.mp3`

---

*Built to run at $0–$3/month. Every component can be swapped for a free alternative.*
