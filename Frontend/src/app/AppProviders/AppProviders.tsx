import type { ReactNode } from "react";
import { ModelCatalogProvider } from "../../context/modelCatalog/ModelCatalogProvider";
import { RetailPricingProvider } from "../../context/retailPricing/RetailPricingProvider";
import { useLanguage } from "../../i18n/translate";

/** Everything shared across tabs: the retail charge and view, and the AI model choice. */
export function AppProviders({ children }: { children: ReactNode }) {
  useLanguage();
  return (
    <RetailPricingProvider><ModelCatalogProvider>{children}</ModelCatalogProvider></RetailPricingProvider>
  );
}
