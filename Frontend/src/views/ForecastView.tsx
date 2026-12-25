import { AgentProgressPanel } from "../components/common/AgentProgressPanel";
import { ErrorPanel, LoadingPanel } from "../components/common/StatusPanels";
import { MetadataPanel } from "../components/common/MetadataPanel";
import { ForecastControls } from "../components/forecast/ForecastControls";
import { ForecastDashboard } from "../components/forecast/ForecastDashboard";
import { ErrorBoundary } from "../components/layout/ErrorBoundary";
import { ProcedurePanel } from "../components/common/ProcedurePanel";
import { useForecastRun } from "../hooks/forecast/useForecastRun";
import { useCollapseWhenResultArrives } from "../hooks/shared/useCollapseWhenResultArrives";
import { buildForecastRunDetails } from "../utils/forecast/forecastRunDetails";
import { tr, useLanguage } from "../i18n/translate";

/** The Forecast tab: procedure, inputs, agent progress, then the result. */
function ForecastView() {
  useLanguage();
  const forecast = useForecastRun();
  const { run, displayedResult } = forecast;
  const procedure = useCollapseWhenResultArrives(run.status === "success");

  return (
    <ErrorBoundary sectionName={tr("tabs.forecast")}><ProcedurePanel featureId="forecast" isExpanded={procedure.isExpanded} onToggle={procedure.toggle} /><ForecastControls
        horizonWeeks={forecast.horizonWeeks}
        onSelectHorizon={forecast.setHorizonWeeks}
        frequency={forecast.frequency}
        onSelectFrequency={forecast.setFrequency}
        isRunning={run.isRunning}
        onGenerate={forecast.runForecast}
      /><AgentProgressPanel featureId="forecast" agentEvents={run.agentEvents} runStatus={run.status} />{run.isRunning && (
        <LoadingPanel
          title={tr("ForecastView.buildingTheForecast")}
          message={
            forecast.aiOverviewEnabled
              ? tr("ForecastView.trainingTheModelsOnThe")
              : tr("ForecastView.trainingTheModelsOnThe2")
          }
        />
      )}{run.status === "error" && (
        <ErrorPanel title={tr("ForecastView.forecastFailed")} message={run.errorMessage} onRetry={forecast.runForecast} />
      )}{run.status === "success" && displayedResult && (
        <ForecastDashboard
          forecastResult={displayedResult}
          selectedSeriesKey={forecast.selectedSeriesKey}
          onSelectSeries={forecast.setSelectedSeriesKey}
          historyWeeksShown={forecast.historyWeeksShown}
          onSelectHistoryWeeks={forecast.setHistoryWeeksShown}
        />
      )}{run.artifactFiles.length > 0 && (
        <MetadataPanel
          panelId="forecast-metadata"
          artifactFiles={run.artifactFiles}
          runDetails={run.result ? buildForecastRunDetails(run.result) : null}
          isRunning={run.isRunning}
        />
      )}</ErrorBoundary>
  );
}

export default ForecastView;
