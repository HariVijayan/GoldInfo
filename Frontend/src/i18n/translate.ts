/**
 * In-browser translation. Nothing here talks to the server.
 *
 * tr / trx   look up a fixed piece of screen text by its key in the
 *            selected language's .json file.
 * tv         translates text built elsewhere (config lists, sentences with
 *            numbers, the server's progress and error messages) by matching it
 *            against the English templates. Anything unknown stays as it is.
 *
 * A key missing from a language falls back to English.
 */
import { createElement, Fragment, useSyncExternalStore, type ReactNode } from "react";
import english from "./english.json";
import hindi from "./hindi.json";
import tamil from "./tamil.json";
import assamese from "./assamese.json";
import bengali from "./bengali.json";
import gujarati from "./gujarati.json";
import kannada from "./kannada.json";
import malayalam from "./malayalam.json";
import manipuri from "./manipuri.json";
import marathi from "./marathi.json";
import odia from "./odia.json";
import punjabi from "./punjabi.json";
import telugu from "./telugu.json";
import urdu from "./urdu.json";

export type Language = "english" | "tamil" | "hindi" | "assamese" | "bengali" | "gujarati" | "kannada" | "malayalam" | "manipuri" | "marathi" | "odia" | "punjabi" | "telugu" | "urdu";

export const LANGUAGE_OPTIONS: { value: Language; label: string; htmlLang: string; locale: string }[] = [
  { value: "english", label: "English", htmlLang: "en", locale: "en-IN" },
  { value: "tamil", label: "தமிழ்", htmlLang: "ta", locale: "ta-IN-u-nu-latn" },
  { value: "assamese", label: "অসমীয়া", htmlLang: "as", locale: "as-IN-u-nu-latn" },
  { value: "bengali", label: "বাংলা", htmlLang: "bn", locale: "bn-IN-u-nu-latn" },
  { value: "gujarati", label: "ગુજરાતી", htmlLang: "gu", locale: "gu-IN-u-nu-latn" },
  { value: "hindi", label: "हिन्दी", htmlLang: "hi", locale: "hi-IN-u-nu-latn" },
  { value: "kannada", label: "ಕನ್ನಡ", htmlLang: "kn", locale: "kn-IN-u-nu-latn" },
  { value: "malayalam", label: "മലയാളം", htmlLang: "ml", locale: "ml-IN-u-nu-latn" },
  { value: "manipuri", label: "ꯃꯤꯇꯩꯂꯣꯟ", htmlLang: "mni", locale: "mni-IN-u-nu-latn" },
  { value: "marathi", label: "मराठी", htmlLang: "mr", locale: "mr-IN-u-nu-latn" },
  { value: "odia", label: "ଓଡ଼ିଆ", htmlLang: "or", locale: "or-IN-u-nu-latn" },
  { value: "punjabi", label: "ਪੰਜਾਬੀ", htmlLang: "pa", locale: "pa-IN-u-nu-latn" },
  { value: "telugu", label: "తెలుగు", htmlLang: "te", locale: "te-IN-u-nu-latn" },
  { value: "urdu", label: "اردو", htmlLang: "ur", locale: "ur-IN-u-nu-latn" },
];

const STORAGE_KEY = "goldTrends.language";

type Tree = { [key: string]: string | Tree };

function flatten(tree: Tree, prefix = "", into = new Map<string, string>()): Map<string, string> {
  for (const [key, value] of Object.entries(tree)) {
    if (typeof value === "string") into.set(prefix + key, value);
    else flatten(value, `${prefix}${key}.`, into);
  }
  return into;
}

const TABLES: Record<Language, Map<string, string>> = {
  english: flatten(english as Tree),
  tamil: flatten(tamil as Tree),
  hindi: flatten(hindi as Tree),
  assamese: flatten(assamese as Tree),
  bengali: flatten(bengali as Tree),
  gujarati: flatten(gujarati as Tree),
  kannada: flatten(kannada as Tree),
  malayalam: flatten(malayalam as Tree),
  manipuri: flatten(manipuri as Tree),
  marathi: flatten(marathi as Tree),
  odia: flatten(odia as Tree),
  punjabi: flatten(punjabi as Tree),
  telugu: flatten(telugu as Tree),
  urdu: flatten(urdu as Tree),
};

const PLACEHOLDER = /\{(\d+)\}/;
/** A template needs this much fixed text, so that it cannot match just anything. */
const MINIMUM_FIXED_CHARACTERS = 2;

const keyByEnglish = new Map<string, string>();
const templates: { pattern: RegExp; key: string; order: number[]; fixedLength: number }[] = [];

for (const [key, text] of TABLES.english) {
  if (!PLACEHOLDER.test(text)) {
    keyByEnglish.set(text, key);
    continue;
  }
  const parts = text.split(/\{(\d+)\}/);
  const fixed = parts.filter((_, index) => index % 2 === 0);
  const fixedLength = fixed.join("").trim().length;
  if (fixedLength < MINIMUM_FIXED_CHARACTERS || !/[A-Za-z]/.test(fixed.join(""))) continue;
  const source = fixed.map((part) => part.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("(.*?)");
  templates.push({
    pattern: new RegExp(`^${source}$`, "s"),
    key,
    order: parts.filter((_, index) => index % 2 === 1).map(Number),
    fixedLength,
  });
}
// The most specific template wins.
templates.sort((first, second) => second.fixedLength - first.fixedLength);

function readStoredLanguage(): Language {
  try {
    const stored = window.localStorage.getItem(STORAGE_KEY);
    return LANGUAGE_OPTIONS.find((option) => option.value === stored)?.value ?? "english";
  } catch {
    return "english";
  }
}

let currentLanguage: Language = readStoredLanguage();
const listeners = new Set<() => void>();

export function setLanguage(language: Language): void {
  currentLanguage = language;
  document.documentElement.lang = LANGUAGE_OPTIONS.find((option) => option.value === language)?.htmlLang ?? "en";
  try {
    window.localStorage.setItem(STORAGE_KEY, language);
  } catch {
    // The choice then lasts only for this visit.
  }
  listeners.forEach((listener) => listener());
}

/** Call in every component that shows text, so that it redraws on a change. */
export function useLanguage(): Language {
  return useSyncExternalStore(
    (listener) => {
      listeners.add(listener);
      return () => listeners.delete(listener);
    },
    () => currentLanguage
  );
}

export function dateLocale(): string {
  return LANGUAGE_OPTIONS.find((option) => option.value === currentLanguage)?.locale ?? "en-IN";
}

function lookUp(key: string): string {
  return TABLES[currentLanguage].get(key) ?? TABLES.english.get(key) ?? key;
}

export function tr(key: string, values: unknown[] = []): string {
  return lookUp(key).replace(/\{(\d+)\}/g, (_, index) => String(tv(values[Number(index)]) ?? ""));
}

/** Like tr, for sentences with markup inside them. */
export function trx(key: string, values: ReactNode[]): ReactNode[] {
  return lookUp(key)
    .split(/\{(\d+)\}/)
    .map((part, index) =>
      createElement(Fragment, { key: index }, index % 2 === 1 ? tv(values[Number(part)]) : part)
    );
}

export function tv<Value>(value: Value): Value {
  if (currentLanguage === "english" || typeof value !== "string") return value;
  const [, before, text, after] = /^(\s*)(.*?)(\s*)$/s.exec(value) as RegExpExecArray;

  // Chart dates such as "Dec 25" or "3 Sept 2026": translate the month only.
  const date = /^(\d{1,2} )?(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sept?|Oct|Nov|Dec)( \d{2,4})?$/.exec(text);
  if (date) {
    const month = keyByEnglish.get(date[2].slice(0, 3));
    if (month) return `${before}${date[1] ?? ""}${lookUp(month)}${date[3] ?? ""}${after}` as Value;
  }

  const exactKey = keyByEnglish.get(text);
  if (exactKey) return `${before}${lookUp(exactKey)}${after}` as Value;

  for (const template of templates) {
    const match = template.pattern.exec(text);
    if (!match) continue;
    if (!TABLES[currentLanguage].has(template.key)) return value;
    const values: string[] = [];
    // A template with little fixed text must only match short fragments, never whole sentences.
    if (template.fixedLength < 6 && match.slice(1).some((part) => part.length > 40 || part.includes(". "))) continue;
    template.order.forEach((placeholder, index) => (values[placeholder] = match[index + 1]));
    return `${before}${tr(template.key, values)}${after}` as Value;
  }
  return value;
}

/** For server text: a generic translated line when there is no translation, so no English slips through. */
export function translateOr(text: string, fallbackKey: string): string {
  const translated = tv(text);
  return currentLanguage !== "english" && translated === text && /[A-Za-z]{3}/.test(text) ? lookUp(fallbackKey) : translated;
}

/** What a downloadable file holds. The server's description is used in English. */
export function describeFile(filename: string, description: string): string {
  if (currentLanguage === "english") return description;
  const key = `files.${filename.replace(/\.[^.]+$/, "")}`;
  return lookUp(TABLES[currentLanguage].has(key) ? key : "files.other");
}
