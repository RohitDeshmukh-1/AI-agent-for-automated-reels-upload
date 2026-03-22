import {
  AbsoluteFill,
  useCurrentFrame,
  useVideoConfig,
  Audio,
  staticFile,
  interpolate,
  spring,
  Img,
} from "remotion";
import data from "../../../captions/word_timestamps.json";
import topicJson from "../public/topic.json";

interface WordTimestamp {
  word: string;
  start: number;
  end: number;
}
const wordTimestamps: WordTimestamp[] = data as WordTimestamp[];
const topicName = topicJson.topic || "AI Explained";

// ─── BRAND CONFIG ───────────────────────────────
const COLORS = [
  "#8b5cf6", // Purple
  "#10b981", // Emerald
  "#06b6d4", // Cyan
  "#f59e0b", // Amber
];

const THEME = {
  bg: "#050510",
  text: "#ffffff",
  font: "'Arial Black', 'Inter', sans-serif",
  handle: "@routineovermood",
};

// ─── DYNAMIC SCENE SYSTEM ───────────────────────────────
const BackgroundScene: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = frame / fps;

  // Scene transition logic (Improved for smoother fades)
  const sceneProgress = interpolate(t, [0, 5, 20, durationInFrames / fps], [0, 1, 2, 3], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const currentScene = Math.max(0, Math.floor(sceneProgress));
  const nextScene = Math.min(2, currentScene + 1);
  const crossfade = sceneProgress % 1;

  const images = ["img_hook.png", "img_concept.png", "img_future.png"];

  return (
    <AbsoluteFill style={{ backgroundColor: THEME.bg, overflow: "hidden" }}>
       {/* Base Image (Slow drift) */}
       <AbsoluteFill style={{ 
         transform: `scale(1.15) translate(${Math.sin(t * 0.1) * 30}px, ${Math.cos(t * 0.1) * 30}px)`, 
         opacity: 0.5 
       }}>
          <Img 
            src={staticFile(images[currentScene] || images[0])} 
            style={{ width: "100%", height: "100%", objectFit: "cover" }} 
          />
       </AbsoluteFill>

       {/* Crossfade Layer */}
       {currentScene < 2 && (
         <AbsoluteFill style={{ 
           transform: `scale(1.15) translate(${Math.sin(t * 0.1) * 30}px, ${Math.cos(t * 0.1) * 30}px)`, 
           opacity: crossfade * 0.5 
         }}>
            <Img 
              src={staticFile(images[nextScene] || images[0])} 
              style={{ width: "100%", height: "100%", objectFit: "cover" }} 
            />
         </AbsoluteFill>
       )}

       {/* Overlay: Dark Vignette & Tech Grid */}
       <AbsoluteFill style={{
         background: `radial-gradient(circle, transparent 15%, rgba(0,0,0,0.9) 100%)`,
       }} />
       
       <AbsoluteFill style={{
         backgroundImage: 'linear-gradient(rgba(139, 92, 246, 0.05) 1px, transparent 1px), linear-gradient(90deg, rgba(6, 182, 212, 0.03) 1px, transparent 1px)',
         backgroundSize: '100px 100px',
         backgroundPosition: `0px ${t * 15}px`,
       }} />
    </AbsoluteFill>
  );
};

// ─── HIGH-IMPACT CAPTIONS ────────────────────────────────
const BigPopCaptions: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const currentTime = frame / fps;

  // Sync Strategy: Buffer the current index to avoid lag
  const currentWordIndex = wordTimestamps.findIndex(
    (w) => currentTime >= w.start && currentTime < w.end
  );

  if (currentWordIndex === -1) return null;

  const wordObj = wordTimestamps[currentWordIndex];
  const word = wordObj.word.toUpperCase().replace(/[.,!?;]$/, "");
  
  const wordAge = frame - (wordObj.start * fps);
  
  // Animation: Quick pop followed by slight settle
  const scale = spring({
    frame: wordAge,
    fps,
    config: { stiffness: 400, damping: 20, mass: 0.5 },
    from: 0.4,
  });

  const rotate = interpolate(wordAge, [0, 8], [currentWordIndex % 2 === 0 ? -12 : 12, 0], {
     extrapolateRight: "clamp"
  });

  const color = COLORS[currentWordIndex % COLORS.length];

  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: 60, zIndex: 50 }}>
      {/* Light glow behind word */}
      <div style={{
        position: 'absolute',
        width: 600,
        height: 300,
        filter: 'blur(150px)',
        background: `${color}33`,
        borderRadius: '50%',
      }} />

      <div style={{
         transform: `scale(${scale}) rotate(${rotate}deg)`,
         fontSize: word.length > 9 ? 110 : 150,
         fontWeight: 950,
         color: "white",
         fontFamily: THEME.font,
         textAlign: "center",
         WebkitTextStroke: "6px black",
         textShadow: `0 15px 40px rgba(0,0,0,0.9), 0 0 30px ${color}88`,
         letterSpacing: -3,
       }}>
         {word}
      </div>
    </AbsoluteFill>
  );
};

// ─── PROGRESS UI ──────────────────────────────────────────
const ProgressUI: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const progress = frame / durationInFrames;

  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      {/* Cinematic Top Progress Bar */}
      <div style={{
        position: 'absolute',
        top: 0,
        left: 0,
        height: 14,
        width: `${progress * 100}%`,
        background: `linear-gradient(90deg, ${COLORS[0]}, ${COLORS[2]})`,
        boxShadow: `0 0 20px ${COLORS[0]}aa`,
        zIndex: 100,
      }} />

      {/* Social Handle */}
      <div style={{
        position: 'absolute',
        bottom: 70,
        left: 70,
        display: 'flex',
        alignItems: 'center',
        gap: 15,
      }}>
        <div style={{ width: 50, height: 5, borderRadius: 2, background: COLORS[0] }} />
        <span style={{ 
          color: 'white', 
          fontSize: 32, 
          fontWeight: 950, 
          fontFamily: THEME.font,
          letterSpacing: 3,
          textShadow: '0 2px 10px rgba(0,0,0,0.5)',
        }}>
          {THEME.handle}
        </span>
      </div>
    </AbsoluteFill>
  );
};

// ─── TOPIC OVERLAY ───────────────────────────────────────
const TopicHeader: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const introFinished = frame > fps * 4;
  
  const introIn = spring({ 
    frame, 
    fps, 
    from: 0, 
    to: 1, 
    config: { stiffness: 80 } 
  });
  
  const floatY = Math.sin(frame / 20) * 10;

  return (
    <div style={{
      position: "absolute",
      top: 150,
      left: 70,
      opacity: introIn,
      transform: `translateX(${interpolate(introIn, [0, 1], [-50, 0])}px) translateY(${floatY}px)`,
      zIndex: 10,
    }}>
       <div style={{
         fontSize: 26,
         fontWeight: 900,
         color: COLORS[0],
         letterSpacing: 5,
         textTransform: 'uppercase',
         fontFamily: THEME.font,
         opacity: 0.8,
       }}>
         AI Education 
       </div>
       <div style={{
         fontSize: 72,
         fontWeight: 950,
         color: "white",
         lineHeight: 0.95,
         maxWidth: "85%",
         fontFamily: THEME.font,
         textShadow: '0 10px 30px rgba(0,0,0,0.8)',
         marginTop: 5,
       }}>
         {topicName.toUpperCase()}
       </div>
    </div>
  );
};

export const Reel: React.FC = () => {
  return (
    <AbsoluteFill>
      <BackgroundScene />
      <TopicHeader />
      <Audio src={staticFile("voiceover.mp3")} />
      <BigPopCaptions />
      <ProgressUI />
    </AbsoluteFill>
  );
};
