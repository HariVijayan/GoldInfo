import { AgentProgressPanel } from "../components/common/AgentProgressPanel";
import { ErrorPanel, LoadingPanel } from "../components/common/StatusPanels";
import { MetadataPanel } from "../components/common/MetadataPanel";
import { ErrorBoundary } from "../components/layout/ErrorBoundary";
import { ProcedurePanel } from "../components/common/ProcedurePanel";
import { MonthlyControls } from "../components/savingsMonthly/MonthlyControls";
import { SavingsMonthlyDashboard } from "../components/savingsMonthly/SavingsMonthlyDashboard";
import { useCollapseWhenResultArrives } from "../hooks/shared/useCollapseWhenResultArrives";
import { useSavingsMonthlyRun } from "../hooks/savingsMonthly/useSavingsMonthlyRun";
import { buildMonthlyRunDetails } from "../utils/savingsMonthly/monthlyRunDetails";
import { tr, useLanguage } from "../i18n/translate";

/** The Savings (Monthly) tab: procedure, form, agent progress, then the result. */
function SavingsMonthlyView() {
  useLanguage();
  const monthly = useSavingsMonthlyRun();
  const { run, displayedResult } = monthly;
  const procedure = useCollapseWhenResultArrives(run.status === "success");

  return (
    <ErrorBoundary sectionName={tr("tabs.savingsMonthly")}><ProcedurePanel featureId="savings-monthly" isExpanded={procedure.isExpanded} onToggle={procedure.toggle} /><MonthlyControls
        formValues={monthly.formValues}
        formErrors={monthly.formErrors}
        onChangeValues={monthly.changeFormValues}
        dataRange={monthly.dataRange.dataRange}
        dataRangeErrorMessage={monthly.dataRange.errorMessage}
        onRetryDataRange={monthly.dataRange.retry}
        isRunning={run.isRunning}
        onSubmit={monthly.runComparison}
      /><AgentProgressPanel featureId="savings-monthly" agentEvents={run.agentEvents} runStatus={run.status} />{run.isRunning && (
        <LoadingPanel
          title={tr("SavingsMonthlyView.comparingMonthlyGoldAndRd")}
          message={
            monthly.aiOverviewEnabled
              ? tr("common.theFirstRunDownloadsThe")
              : tr("common.theFirstRunDownloadsThe2")
          }
        />
      )}{run.status === "error" && (
        <ErrorPanel title={tr("common.comparisonFailed")} message={run.errorMessage} onRetry={monthly.runComparison} />
      )}{run.status === "success" && displayedResult && <SavingsMonthlyDashboard monthlyResult={displayedResult} />}{run.artifactFiles.length > 0 && (
        <MetadataPanel
          panelId="monthly-metadata"
          artifactFiles={run.artifactFiles}
          runDetails={run.result ? buildMonthlyRunDetails(run.result) : null}
          isRunning={run.isRunning}
        />
      )}</ErrorBoundary>
  );
}

export default SavingsMonthlyView;
