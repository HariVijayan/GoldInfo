import { Suspense, useState } from "react";
import { LoadingPanel } from "../../components/common/StatusPanels";
import { DisclaimerOverlay } from "../../components/layout/DisclaimerOverlay";
import { AppHeader } from "../../components/layout/AppShell";
import { ErrorBoundary } from "../../components/layout/ErrorBoundary";
import { FeatureTabs } from "../../components/layout/AppShell";
import { PriceViewNotice } from "../../components/layout/AppShell";
import { SkipLink } from "../../components/layout/AppShell";
import {
  DEFAULT_FEATURE_ID,
  FEATURE_OPTIONS,
  featurePanelId,
  featureTabId,
} from "../../config/shared/featureConfig";
import type { FeatureId } from "../../types/shared/featureTypes";
import { AppProviders } from "../AppProviders";
import { FEATURE_VIEWS } from "./featureViews";
import { tr, tv, useLanguage } from "../../i18n/translate";

/**
 * The page, top to bottom: the fixed header, the price view notice, the
 * five feature tabs, the open tab, and the footer.
 *
 * A tab is created the first time it is opened and then kept (hidden when
 * another tab is shown), so what you entered and the result you got are
 * still there when you come back.
 */
function App() {
  const [hasAccepted, setHasAccepted] = useState(false);
  useLanguage();
  const [activeFeatureId, setActiveFeatureId] = useState<FeatureId>(DEFAULT_FEATURE_ID);
  const [openedFeatureIds, setOpenedFeatureIds] = useState<ReadonlySet<FeatureId>>(
    () => new Set([DEFAULT_FEATURE_ID])
  );

  const selectFeature = (featureId: FeatureId) => {
    setActiveFeatureId(featureId);
    setOpenedFeatureIds((currentIds) => (currentIds.has(featureId) ? currentIds : new Set(currentIds).add(featureId)));
  };

  return (
    <AppProviders>{!hasAccepted && <DisclaimerOverlay onAccept={() => setHasAccepted(true)} />}
      {/* Nothing behind the notice can be clicked or focused until it is accepted. */}
      <div inert={!hasAccepted}>
      <SkipLink /><AppHeader /><main id="main-content" className="container app-main" tabIndex={-1}><PriceViewNotice /><FeatureTabs activeFeatureId={activeFeatureId} onSelectFeature={selectFeature} />{FEATURE_OPTIONS.filter((feature) => openedFeatureIds.has(feature.id)).map((feature) => {
          const FeatureView = FEATURE_VIEWS[feature.id];
          return (
            <div
              key={feature.id}
              className="view"
              role="tabpanel"
              id={featurePanelId(feature.id)}
              aria-labelledby={featureTabId(feature.id)}
              hidden={activeFeatureId !== feature.id}
            ><ErrorBoundary sectionName={tv(feature.label)}><Suspense fallback={<LoadingPanel title={tr("App.loading", [feature.label])} message={tr("App.oneMoment")} />}><FeatureView /></Suspense></ErrorBoundary></div>
          );
        })}</main>      </div></AppProviders>
  );
}

export default App;
