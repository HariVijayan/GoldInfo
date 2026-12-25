/**
 * Procedure, shared by every function: what the tab does, step by step.
 */
import { ListChecks } from "lucide-react";
import { PROCEDURE_CONTENT } from "../../config/procedure/procedureContent";
import { FEATURE_OPTIONS } from "../../config/shared/featureConfig";
import type { FeatureId } from "../../types/shared/featureTypes";
import { CollapsiblePanel } from "./CollapsiblePanel";
import { tr, tv, useLanguage } from "../../i18n/translate";

type ProcedurePanelProps = {
  featureId: FeatureId;
  isExpanded: boolean;
  onToggle: () => void;
};

/** Static explanation of a tab: its purpose, what goes in, how it works, what comes out. */
export function ProcedurePanel({ featureId, isExpanded, onToggle }: ProcedurePanelProps) {
  useLanguage();
  const content = PROCEDURE_CONTENT[featureId];
  const featureLabel = FEATURE_OPTIONS.find((feature) => feature.id === featureId)?.label ?? featureId;

  return (
    <CollapsiblePanel
      panelId={`procedure-${featureId}`}
      title={<span className="panel-title"><ListChecks aria-hidden="true" />{tr("ProcedurePanel.procedure")}</span>}
      summary={featureLabel}
      isExpanded={isExpanded}
      onToggle={onToggle}
    ><div className="procedure"><p className="procedure-purpose">{tv(content.purpose)}</p><div className="procedure-columns"><section aria-label={tr("ProcedurePanel.whatGoesIn")}><h3>{tr("ProcedurePanel.whatGoesIn")}</h3><ul>{content.goesIn.map((item) => (
                <li key={item}>{tv(item)}</li>
              ))}</ul></section><section aria-label={tr("ProcedurePanel.howItWorks")}><h3>{tr("ProcedurePanel.howItWorks")}</h3><ol>{content.steps.map((step) => (
                <li key={step}>{tv(step)}</li>
              ))}</ol></section><section aria-label={tr("ProcedurePanel.whatComesOut")}><h3>{tr("ProcedurePanel.whatComesOut")}</h3><ul>{content.comesOut.map((item) => (
                <li key={item}>{tv(item)}</li>
              ))}</ul></section></div></div></CollapsiblePanel>
  );
}
