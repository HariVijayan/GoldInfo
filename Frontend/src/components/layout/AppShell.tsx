/**
 * The frame around every function: skip link, header, function tabs, price view notice and footer.
 */
import { DISCLAIMER_BODY, DISCLAIMER_HEADLINE } from "../../config/shared/disclaimerText";
import { GOLD_LABEL } from "../../config/shared/displayLabels";
import { PROJECT_NAME } from "../../config/shared/projectConfig";
import { FEATURE_OPTIONS, featurePanelId, featureTabId } from "../../config/shared/featureConfig";
import { useRetailPricing } from "../../hooks/shared/useRetailPricing";
import type { FeatureId } from "../../types/shared/featureTypes";
import { ModelSelector } from "./ModelSelector";
import { RetailPricingControls } from "./RetailPricingControls";

/**
 * The fixed top bar: title, the AI model, and the retail charge with its
 * Original / Retail switch. It stays in view while the page scrolls, so
 * the switch is always one click away.
 */
export function AppHeader() {
  return (
    <header className="app-header">
      <div className="container app-header-inner">
        <div className="app-header-brand">
          <h1>{PROJECT_NAME}</h1>
          <p>{GOLD_LABEL} trends in rupees</p>
        </div>
        <div className="app-header-controls">
          <ModelSelector />
          <RetailPricingControls />
        </div>
      </div>
    </header>
  );
}

/** The one place the app says its values are indicative only. */
export function AppFooter() {
  return (
    <footer className="app-footer">
      <div className="container">
        <p>
          <strong>{DISCLAIMER_HEADLINE}</strong> {DISCLAIMER_BODY}
        </p>
      </div>
    </footer>
  );
}

/** Lets keyboard users jump past the fixed header and the tabs. */
export function SkipLink() {
  return (
    <a className="skip-link" href="#main-content">
      Skip to main content
    </a>
  );
}

type FeatureTabsProps = {
  activeFeatureId: FeatureId;
  onSelectFeature: (featureId: FeatureId) => void;
};

/** The five features, as tabs. */
export function FeatureTabs({ activeFeatureId, onSelectFeature }: FeatureTabsProps) {
  return (
    <div className="tab-list view-tabs" role="tablist" aria-label="Features">
      {FEATURE_OPTIONS.map((feature) => (
        <button
          key={feature.id}
          type="button"
          role="tab"
          id={featureTabId(feature.id)}
          aria-selected={activeFeatureId === feature.id}
          aria-controls={featurePanelId(feature.id)}
          className="tab-button"
          onClick={() => onSelectFeature(feature.id)}
        >
          {feature.label}
        </button>
      ))}
    </div>
  );
}

/** What the Retail view means on each tab. The percentage is added when shown. */
const RETAIL_MEANING: Record<FeatureId, string> = {
  analysis: "INR gold prices, statistics and the AI overview include the retail charge. USD prices and USD/INR are unchanged.",
  trend: "Trend prices include the retail charge. Trend dates, percentage moves and headlines are the same in both views.",
  forecast: "INR per gram prices, ranges and history include the retail charge. Percentage changes, USD prices and USD/INR are unchanged.",
  savings: "Gold is bought at the retail price and valued at the original price, the way a buyer-back roughly pays.",
  "savings-monthly": "Each month's gold is bought at the retail price and valued at the original price. The RD is unaffected.",
};

const ORIGINAL_MEANING =
  "INR gold prices are the converted international price (gold in USD times USD/INR), with no retail charge.";

/** The gold strip under the header that says which prices every tab is showing. */
export function PriceViewNotice({ featureId }: { featureId: FeatureId }) {
  const { priceView, retailChargePct } = useRetailPricing();
  const isRetail = priceView === "retail";

  return (
    <p className={isRetail ? "price-view-notice price-view-notice-retail" : "price-view-notice"} role="status">
      <strong>{isRetail ? `Retail prices (+${retailChargePct}%)` : "Original prices"}</strong>
      <span>{isRetail ? RETAIL_MEANING[featureId] : ORIGINAL_MEANING}</span>
    </p>
  );
}
