import { useId, useState } from "react";
import { tr, tv, trx, useLanguage } from "../../i18n/translate";

/** The "i" button that explains the confidence score. It works by click, touch and keyboard. */
export function ConfidenceInfo({ minimumPct }: { minimumPct: number }) {
  useLanguage();
  const [isOpen, setIsOpen] = useState(false);
  const textId = useId();

  return (
    <div className="trend-info"><span>{tr("ConfidenceInfo.confidence")}</span><button
        type="button"
        className="trend-info-button"
        aria-label={tr("ConfidenceInfo.whatIsTheConfidenceScore")}
        aria-expanded={isOpen}
        aria-controls={textId}
        onClick={() => setIsOpen((current) => !current)}
      >i
      </button><p id={textId} className="trend-info-text" hidden={!isOpen}>{trx("ConfidenceInfo.howLikelyTheHeadlineIs", [tv(minimumPct)])}</p></div>
  );
}
