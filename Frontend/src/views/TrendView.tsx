import { AgentProgressPanel } from "../components/common/AgentProgressPanel";
import { AiOverviewPanel } from "../components/common/AiOverviewPanel";
import { MetadataPanel } from "../components/common/MetadataPanel";
import { ProcedurePanel } from "../components/common/ProcedurePanel";
import { ErrorPanel } from "../components/common/StatusPanels";
import { ErrorBoundary } from "../components/layout/ErrorBoundary";
import { TrendControls } from "../components/trend/TrendControls";
import { TrendResults } from "../components/trend/TrendResults";
import { useCollapseWhenResultArrives } from "../hooks/shared/useCollapseWhenResultArrives";
import { useRetailPricing } from "../hooks/shared/useRetailPricing";
import { useTrendRun } from "../hooks/trend/useTrendRun";
import { buildAiOverviewDetailItem } from "../utils/shared/aiOverviewDescription";
import { tr, useLanguage } from "../i18n/translate";

/** The Trend analysis tab: procedure, inputs, agent progress, overview, then each trend period. */
function TrendView() {
  useLanguage();
  const trend = useTrendRun();
  const { run } = trend;
  const { priceView, retailChargePct } = useRetailPricing();
  const procedure = useCollapseWhenResultArrives(run.status === "success");
  const priceMultiplier = priceView === "retail" ? 1 + retailChargePct / 100 : 1;
  const result = run.result;

  return (
    <ErrorBoundary sectionName={tr("tabs.trendAnalysis")}><ProcedurePanel featureId="trend" isExpanded={procedure.isExpanded} onToggle={procedure.toggle} /><TrendControls trend={trend} /><AgentProgressPanel featureId="trend" agentEvents={run.agentEvents} runStatus={run.status} />{run.status === "error" && (
        <ErrorPanel title={tr("TrendView.trendAnalysisFailed")} message={run.errorMessage} onRetry={trend.runTrendAnalysis} />
      )}{run.status === "success" && result && (
        <>{result.spikes.length + result.falls.length > 0 && (
            <AiOverviewPanel aiOverview={result.ai_overview} priceView={priceView} />
          )}<TrendResults key={result.run_id} result={result} priceMultiplier={priceMultiplier} /></>
      )}{run.artifactFiles.length > 0 && (
        <MetadataPanel
          panelId="trend-metadata"
          artifactFiles={run.artifactFiles}
          runDetails={
            result
              ? [
                  { label: tr("TrendView.run"), value: result.run_id },
                  { label: tr("TrendView.data"), value: tr("common.to", [result.data_start, result.data_end]) },
                  { label: tr("TrendView.headlineThreshold"), value: `${result.request.relevance_threshold_pct}%` },
                  buildAiOverviewDetailItem(result.ai_overview),
                ]
              : null
          }
          isRunning={run.isRunning}
        />
      )}</ErrorBoundary>
  );
}

export default TrendView;
