/**
 * The frame around every function: skip link, header, function tabs, price view notice and footer.
 */
import { HeaderMenu } from "./HeaderMenu";
import { useMediaQuery } from "../../hooks/shared/useMediaQuery";
import { FEATURE_ICONS } from "../../config/shared/featureIcons";
import { ThemeToggle } from "./ThemeToggle";
import { LanguageSelect } from "./LanguageSelect";
import { GOLD_LABEL } from "../../config/shared/displayLabels";
import { PROJECT_NAME } from "../../config/shared/projectConfig";
import { FEATURE_OPTIONS, featurePanelId, featureTabId } from "../../config/shared/featureConfig";
import { useRetailPricing } from "../../hooks/shared/useRetailPricing";
import type { FeatureId } from "../../types/shared/featureTypes";
import { ModelSelector } from "./ModelSelector";
import { RetailPricingControls } from "./RetailPricingControls";
import { tv, trx, tr, useLanguage } from "../../i18n/translate";

/**
 * The fixed top bar: title, the AI model, and the retail charge with its
 * Original / Retail switch. It stays in view while the page scrolls, so
 * the switch is always one click away.
 */
export function AppHeader() {
  useLanguage();
  // Narrower than this, the controls cannot share one row with the name.
  const isCompact = useMediaQuery("(max-width: 1099px)");
  const controls = (
    <>
      <ThemeToggle />
      <LanguageSelect id="header-language" />
      <ModelSelector />
      <RetailPricingControls />
    </>
  );
  return (
    <header className="app-header"><div className="container app-header-inner"><div className="app-header-brand"><h1>{tv(PROJECT_NAME)}</h1><p>{trx("AppShell.trendsInRupees", [tv(GOLD_LABEL)])}</p></div>{isCompact ? <HeaderMenu>{controls}</HeaderMenu> : <div className="app-header-controls">{controls}</div>}</div></header>
  );
}

/** Lets keyboard users jump past the fixed header and the tabs. */
export function SkipLink() {
  useLanguage();
  return (
    <a className="skip-link" href="#main-content">{tr("AppShell.skipToMainContent")}</a>
  );
}

type FeatureTabsProps = {
  activeFeatureId: FeatureId;
  onSelectFeature: (featureId: FeatureId) => void;
};

/** The five features, as tabs. */
export function FeatureTabs({ activeFeatureId, onSelectFeature }: FeatureTabsProps) {
  useLanguage();
  return (
    <div className="tab-list view-tabs" role="tablist" aria-label={tr("AppShell.features")}>{FEATURE_OPTIONS.map((feature) => {
        const Icon = FEATURE_ICONS[feature.id];
        return (
        <button
          key={feature.id}
          type="button"
          role="tab"
          id={featureTabId(feature.id)}
          aria-selected={activeFeatureId === feature.id}
          aria-controls={featurePanelId(feature.id)}
          className="tab-button"
          onClick={() => onSelectFeature(feature.id)}
        ><Icon aria-hidden="true" />{tv(feature.label)}</button>
        );
      })}</div>
  );
}

/** The gold strip under the header that says which prices every tab is showing. */
export function PriceViewNotice() {
  useLanguage();
  const { priceView, retailChargePct } = useRetailPricing();
  const isRetail = priceView === "retail";

  return (
    <p className={isRetail ? "price-view-notice price-view-notice-retail" : "price-view-notice"} role="status"><strong>{tv(isRetail ? `Retail prices (+${retailChargePct}%)` : "Original prices")}</strong></p>
  );
}
