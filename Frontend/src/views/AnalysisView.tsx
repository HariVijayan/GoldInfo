import { AnalysisControls } from "../components/analysis/AnalysisControls";
import { AnalysisDashboard } from "../components/analysis/AnalysisDashboard";
import { AgentProgressPanel } from "../components/common/AgentProgressPanel";
import { ErrorPanel } from "../components/common/StatusPanels";
import { MetadataPanel } from "../components/common/MetadataPanel";
import { ErrorBoundary } from "../components/layout/ErrorBoundary";
import { ProcedurePanel } from "../components/common/ProcedurePanel";
import { useAnalysisRun } from "../hooks/analysis/useAnalysisRun";
import { useCollapseWhenResultArrives } from "../hooks/shared/useCollapseWhenResultArrives";
import { buildAnalysisRunDetails } from "../utils/analysis/analysisRunDetails";
import { tr, useLanguage } from "../i18n/translate";

/** The Price analysis tab: procedure, inputs, agent progress, then the result. */
function AnalysisView() {
  useLanguage();
  const analysis = useAnalysisRun();
  const { run, displayedResult } = analysis;
  const procedure = useCollapseWhenResultArrives(run.status === "success");

  return (
    <ErrorBoundary sectionName={tr("tabs.priceAnalysis")}><ProcedurePanel featureId="analysis" isExpanded={procedure.isExpanded} onToggle={procedure.toggle} /><AnalysisControls
        selectedPeriod={analysis.selectedPeriod}
        onSelectPeriod={analysis.setSelectedPeriod}
        isRunning={run.isRunning}
        canAnalyze={analysis.canAnalyze}
        onAnalyze={analysis.runAnalysis}
      /><AgentProgressPanel featureId="analysis" agentEvents={run.agentEvents} runStatus={run.status} />{run.status === "error" && (
        <ErrorPanel title={tr("AnalysisView.analysisFailed")} message={run.errorMessage} onRetry={analysis.runAnalysis} />
      )}{run.status === "success" && displayedResult && (
        <AnalysisDashboard
          analysisResult={displayedResult}
          pricePoints={analysis.pricePoints}
          selectedPeriodLabel={analysis.selectedPeriodLabel}
          selectedSeriesKey={analysis.chart.selectedSeriesKey}
          onSelectSeries={analysis.chart.setSelectedSeriesKey}
          selectedRangeKey={analysis.chart.selectedRangeKey}
          onSelectRange={analysis.chart.setSelectedRangeKey}
          coveredRangeKeys={analysis.chart.coveredRangeKeys}
          buyingBenchmarks={analysis.buyingBenchmarks}
        />
      )}{run.artifactFiles.length > 0 && (
        <MetadataPanel
          panelId="analysis-metadata"
          artifactFiles={run.artifactFiles}
          runDetails={run.result ? buildAnalysisRunDetails(run.result) : null}
          isRunning={run.isRunning}
        />
      )}</ErrorBoundary>
  );
}

export default AnalysisView;
