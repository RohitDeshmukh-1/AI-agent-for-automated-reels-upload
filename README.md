# 🎭 AI Reels Automation — Cinematic Education Series

Automate the creation of high-impact, educational Instagram Reels about modern AI (Agentic AI, MCP, RAG, etc.). Features a **Premium "Hormozi-style" design** with AI-generated cinematic visuals.

## 🏗️ Architecture Diagram

```mermaid
graph TD
    A[Topic Queue: research/topics.txt] --> B{Pipeline Orchestrator}
    B -->|Groq LLaMA 3.3| C[Script Gen: research/fetch_news.py]
    C -->|Hook, Concept, Future| D[Image Prompts: generate_image_prompts.py]
    D -->|Manual Image Gen| E[Graphics: video/my-reel/public/]
    B -->|Edge-TTS| F[Voiceover: voice/generate_voice.py]
    F -->|Whisper Fallback| G[Captions: captions/generate_captions.py]
    G -->|React + TS| H[Remotion Render: video/my-reel/src/Reel.tsx]
    H -->|FFmpeg| I[Final Video: output/reel.mp4]
    I -->|Instagram API| J[Social Posting]
```

## 🚀 Key Features

- **🎓 Educational Curriculum**: Teaches Agentic AI, MCP, VectorDBs with structured, viral scripts.
- **🖼️ Cinematic Graphics**: Every video features 3 unique AI-generated images (Hook, Concept, Fact).
- **💥 Pop Captions**: High-energy, spring-animated, single-word captions for maximum retention.
- **🛠️ Self-Healing Pipeline**: Automatic fallbacks for captions (Whisper -> Linear) and uploads.
- **⚡ Super-Fast Inferencing**: Optimized for Groq (LPUs) for near-instant script and prompt generation.

## 📁 Project Structure

- `research/` — Topic queue, topic researcher, and image prompt generation.
- `scripts/` — LLaMA-powered educational scriptwriting.
- `voice/` — Professional edge-tts voiceover engine.
- `captions/` — Multi-tier word-timestamp synchronization.
- `video/` — Remotion React template with dynamic visual scenes.
- `output/` — The final processed 9:16 vertical videos.

## 🚦 Getting Started

1.  **Configure `.env`**: Add `GROQ_API_KEY`, `LLM_MODEL`, and Instagram credentials.
2.  **Define Topics**: Add yours to [topics.txt](file:///c:/ML/AI%20reels/research/topics.txt).
3.  **Run Pipeline**:
    ```bash
    python run_pipeline.py
    ```
4.  **Graphics Integration**: 
    The pipeline will generate image prompts in `research/image_prompts.json`.
    Save the corresponding images as `img_hook.png`, `img_concept.png`, and `img_future.png` in `video/my-reel/public/` for a premium cinematic experience.

---
Built by @routineovermood 🚀🎬
