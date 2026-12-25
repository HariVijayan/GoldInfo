import { Component, type ErrorInfo, type ReactNode } from "react";
import { tr, tv, trx } from "../../i18n/translate";

type ErrorBoundaryProps = {
  /** Names the part of the page that failed, for the message. */
  sectionName: string;
  children: ReactNode;
};

type ErrorBoundaryState = { hasFailed: boolean };

/**
 * Keeps one broken section from blanking the whole page. The message is
 * generic on purpose: error details are not shown on screen.
 */
export class ErrorBoundary extends Component<ErrorBoundaryProps, ErrorBoundaryState> {
  override state: ErrorBoundaryState = { hasFailed: false };

  static getDerivedStateFromError(): ErrorBoundaryState {
    return { hasFailed: true };
  }

  override componentDidCatch(_caughtError: Error, _errorInfo: ErrorInfo): void {
    // Rendering errors are contained here. Nothing is logged to the console or sent anywhere.
  }

  override render() {
    if (!this.state.hasFailed) return this.props.children;

    return (
      <section className="panel error-panel" role="alert"><h2>{tr("ErrorBoundary.somethingWentWrong")}</h2><p>{trx("ErrorBoundary.theSectionCouldNotBe", [tv(this.props.sectionName)])}</p><button type="button" className="secondary-button" onClick={() => this.setState({ hasFailed: false })}>{tr("common.tryAgain")}</button></section>
    );
  }
}
