import { AgentProgressPanel } from "../components/common/AgentProgressPanel";
import { AiOverviewPanel } from "../components/common/AiOverviewPanel";
import { ChoiceGroup, FormTextField } from "../components/common/FormControls";
import { MetadataPanel } from "../components/common/MetadataPanel";
import { ProcedurePanel } from "../components/common/ProcedurePanel";
import { ErrorPanel } from "../components/common/StatusPanels";
import { ErrorBoundary } from "../components/layout/ErrorBoundary";
import { TrendPeriodCard } from "../components/trend/TrendPeriodCard";
import { PERIOD_OPTIONS } from "../config/analysis/analysisConfig";
import { useCollapseWhenResultArrives } from "../hooks/shared/useCollapseWhenResultArrives";
import { useRetailPricing } from "../hooks/shared/useRetailPricing";
import { useTrendRun } from "../hooks/trend/useTrendRun";
import { buildAiOverviewDetailItem } from "../utils/shared/aiOverviewDescription";

/** The Trend analysis tab: procedure, inputs, agent progress, overview, then each trend period. */
function TrendView() {
  const trend = useTrendRun();
  const { run } = trend;
  const { priceView, retailChargePct } = useRetailPricing();
  const procedure = useCollapseWhenResultArrives(run.status === "success");
  const priceMultiplier = priceView === "retail" ? 1 + retailChargePct / 100 : 1;
  const result = run.result;

  return (
    <ErrorBoundary sectionName="Trend Analysis">
      <ProcedurePanel featureId="trend" isExpanded={procedure.isExpanded} onToggle={procedure.toggle} />

      <section className="panel controls" aria-label="Trend analysis settings">
        <div className="control-groups">
          <ChoiceGroup
            label="History period"
            options={PERIOD_OPTIONS}
            value={trend.selectedPeriod}
            onChange={trend.setSelectedPeriod}
            disabled={run.isRunning}
          />
          <FormTextField
            idPrefix="trend"
            fieldName="threshold"
            label="Smallest spike or fall (%)"
            hint="Leave empty for the default."
            inputMode="decimal"
            placeholder="Default"
            value={trend.thresholdText}
            error={trend.thresholdError}
            disabled={run.isRunning}
            onChange={(event) => trend.setThresholdText(event.target.value)}
          />
        </div>
        <button
          type="button"
          className="primary-button"
          onClick={trend.runTrendAnalysis}
          disabled={run.isRunning || Boolean(trend.thresholdError)}
        >
          {run.isRunning ? "Analyzing…" : "Analyze trends"}
        </button>
      </section>

      <AgentProgressPanel featureId="trend" agentEvents={run.agentEvents} runStatus={run.status} />

      {run.status === "error" && (
        <ErrorPanel title="Trend analysis failed" message={run.errorMessage} onRetry={trend.runTrendAnalysis} />
      )}

      {run.status === "success" && result && (
        <>
          {result.periods.length > 0 && <AiOverviewPanel aiOverview={result.ai_overview} priceView={priceView} />}

          <p className="trend-summary" role="status">
            {result.periods.length === 0
              ? `No turned spike or fall of ${result.request.threshold_pct}% or more in this period. Try a smaller percentage or a longer period.`
              : `Showing ${result.periods.length} of ${result.periods_found} spikes and falls of ${result.request.threshold_pct}% or more, newest first.`}
          </p>

          {result.periods.map((period, index) => (
            <TrendPeriodCard
              key={`${result.run_id}-${period.inference_date}`}
              period={period}
              priceMultiplier={priceMultiplier}
              isExpandedAtFirst={index === 0}
            />
          ))}
        </>
      )}

      {run.artifactFiles.length > 0 && (
        <MetadataPanel
          panelId="trend-metadata"
          artifactFiles={run.artifactFiles}
          runDetails={
            result
              ? [
                  { label: "Run", value: result.run_id },
                  { label: "Data", value: `${result.data_start} to ${result.data_end}` },
                  { label: "Headline threshold", value: `${result.request.relevance_threshold_pct}%` },
                  buildAiOverviewDetailItem(result.ai_overview),
                ]
              : null
          }
          isRunning={run.isRunning}
        />
      )}
    </ErrorBoundary>
  );
}

export default TrendView;
