/**
 * The project name, set by VITE_PROJECT_NAME in Frontend/.env, so renaming the
 * project never needs a code change. The fallback is used only when the
 * setting is missing.
 */
const FALLBACK_PROJECT_NAME = "Gold Trends";

export const PROJECT_NAME: string = String(import.meta.env.VITE_PROJECT_NAME ?? "").trim() || FALLBACK_PROJECT_NAME;

/** The name made safe for browser storage keys and file names, for example "gold-trends". */
export const PROJECT_SLUG: string =
  PROJECT_NAME.toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "") || "app";
