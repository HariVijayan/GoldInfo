
import { translateOr, tv, tr, useLanguage } from "../../i18n/translate";/**
 * Panels for the two states of a run that has no result: waiting and failed.
 */


type LoadingPanelProps = { title: string; message: string };

/** Shown while a request is running. */
export function LoadingPanel({ title, message }: LoadingPanelProps) {
  useLanguage();
  return (
    <section className="panel loading-panel" role="status" aria-live="polite"><span className="spinner" aria-hidden="true" /><div><h2>{tv(title)}</h2><p>{tv(message)}</p></div></section>
  );
}

type ErrorPanelProps = { title: string; message: string; onRetry: () => void };

/** Shown when a request failed, with a way to try again. */
export function ErrorPanel({ title, message, onRetry }: ErrorPanelProps) {
  useLanguage();
  return (
    <section className="panel error-panel" role="alert"><h2>{tv(title)}</h2><p>{translateOr(message, "fallback.error")}</p><button type="button" className="secondary-button" onClick={onRetry}>{tr("common.tryAgain")}</button></section>
  );
}
