import { LANGUAGE_OPTIONS, setLanguage, tr, useLanguage, type Language } from "../../i18n/translate";

/** The language dropdown, shown in the header and on the opening overlay. */
export function LanguageSelect({ id }: { id: string }) {
  const language = useLanguage();

  return (
    <div className="language-select">
      <label htmlFor={id}>{tr("language.label")}</label>
      <select id={id} value={language} onChange={(event) => setLanguage(event.target.value as Language)}>
        {LANGUAGE_OPTIONS.map((option) => (
          <option key={option.value} value={option.value} lang={option.htmlLang}>
            {option.label}
          </option>
        ))}
      </select>
    </div>
  );
}
