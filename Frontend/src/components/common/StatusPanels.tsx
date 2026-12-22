/**
 * Panels for the two states of a run that has no result: waiting and failed.
 */


type LoadingPanelProps = { title: string; message: string };

/** Shown while a request is running. */
export function LoadingPanel({ title, message }: LoadingPanelProps) {
  return (
    <section className="panel loading-panel" role="status" aria-live="polite">
      <span className="spinner" aria-hidden="true" />
      <div>
        <h2>{title}</h2>
        <p>{message}</p>
      </div>
    </section>
  );
}

type ErrorPanelProps = { title: string; message: string; onRetry: () => void };

/** Shown when a request failed, with a way to try again. */
export function ErrorPanel({ title, message, onRetry }: ErrorPanelProps) {
  return (
    <section className="panel error-panel" role="alert">
      <h2>{title}</h2>
      <p>{message}</p>
      <button type="button" className="secondary-button" onClick={onRetry}>
        Try again
      </button>
    </section>
  );
}
