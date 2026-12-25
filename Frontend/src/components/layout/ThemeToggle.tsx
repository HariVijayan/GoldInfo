import { Moon, Sun } from "lucide-react";
import { tr, useLanguage } from "../../i18n/translate";
import { setTheme, useTheme } from "../../theme/theme";

/** The light / dark switch, shown in the header and on the opening overlay. */
export function ThemeToggle() {
  useLanguage();
  const theme = useTheme();

  return (
    <div className="theme-toggle" role="group" aria-label={tr("theme.label")}>
      {(["light", "dark"] as const).map((option) => (
        <button key={option} type="button" aria-pressed={theme === option} onClick={() => setTheme(option)}>
          {option === "light" ? <Sun aria-hidden="true" /> : <Moon aria-hidden="true" />} {tr(`theme.${option}`)}
        </button>
      ))}
    </div>
  );
}
