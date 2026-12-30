import { useEffect, useRef, useState } from "react";
import { PROJECT_NAME } from "../../config/shared/projectConfig";
import { tr, useLanguage } from "../../i18n/translate";
import { ThemeToggle } from "./ThemeToggle";
import { LanguageSelect } from "./LanguageSelect";

const WAIT_SECONDS = 5;
const POINTS = ["purpose", "accuracy", "original", "retail", "views", "estimates", "ai", "news", "privacy"];

/** Everything the reader should know about the figures, shown once per load, here and nowhere else. */
export function DisclaimerOverlay({ onAccept }: { onAccept: () => void }) {
  useLanguage();
  const [secondsLeft, setSecondsLeft] = useState(WAIT_SECONDS);
  const dialogRef = useRef<HTMLDivElement>(null);

  useEffect(() => dialogRef.current?.focus(), []);

  useEffect(() => {
    if (secondsLeft === 0) return;
    const timer = window.setTimeout(() => setSecondsLeft(secondsLeft - 1), 1000);
    return () => window.clearTimeout(timer);
  }, [secondsLeft]);

  return (
    <div className="overlay-backdrop">
      <div ref={dialogRef} className="overlay-card" role="dialog" aria-modal="true" aria-labelledby="overlay-title overlay-subtitle" tabIndex={-1}>
        <div className="overlay-header">
          <h2 id="overlay-title">{PROJECT_NAME}</h2>
          <div className="overlay-controls">
            <ThemeToggle />
            <LanguageSelect id="overlay-language" />
          </div>
        </div>
        <h3 id="overlay-subtitle" className="overlay-title">{tr("disclaimer.title")}</h3>
        <div className="overlay-body">
          <p>{tr("disclaimer.lead")}</p>
          <ul>
            {POINTS.map((point) => (
              <li key={point}>{tr(`disclaimer.${point}`)}</li>
            ))}
          </ul>
        </div>
        <button type="button" className="primary-button" disabled={secondsLeft > 0} onClick={onAccept}>
          {tr("disclaimer.accept")}
          {secondsLeft > 0 && ` (${secondsLeft})`}
        </button>
      </div>
    </div>
  );
}
