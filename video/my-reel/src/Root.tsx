import { Composition } from "remotion";
import { Reel } from "./Reel";
import data from "../../../captions/word_timestamps.json";

interface WordTimestamp {
  word: string;
  start: number;
  end: number;
}
const wordTimestamps: WordTimestamp[] = data as WordTimestamp[];

const lastWord = wordTimestamps[wordTimestamps.length - 1];
// Ensure minimum 30 seconds, pad +2s after last word
const durationInSeconds = lastWord ? Math.max(lastWord.end + 2, 30) : 45;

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
