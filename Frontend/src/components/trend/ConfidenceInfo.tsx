import { useId, useState } from "react";

/** The "i" button that explains the confidence score. It works by click, touch and keyboard. */
export function ConfidenceInfo({ minimumPct }: { minimumPct: number }) {
  const [isOpen, setIsOpen] = useState(false);
  const textId = useId();

  return (
    <div className="trend-info">
      <span>Confidence</span>
      <button
        type="button"
        className="trend-info-button"
        aria-label="What is the confidence score?"
        aria-expanded={isOpen}
        aria-controls={textId}
        onClick={() => setIsOpen((current) => !current)}
      >
        i
      </button>
      <p id={textId} className="trend-info-text" hidden={!isOpen}>
        How likely the headline is about a gold price move in this direction, judged from its wording by a small local
        model. It does not prove the story caused the move. Headlines below {minimumPct}% are not shown.
      </p>
    </div>
  );
}
