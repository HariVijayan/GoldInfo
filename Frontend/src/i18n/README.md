# Screen translations

`english.json` holds the source text. `tamil.json` and `hindi.json` use the same keys; a missing key shows English.

- Fixed text in a component: `tr("Component.key")`, or `trx` when it contains markup.
- Config lists, sentences with numbers and server messages: `tv(text)` matches them against the English templates.
  If you reword a server progress or error message, update `english.json` too, or it will show untranslated.
- AI Overview text and news headlines are never translated.
