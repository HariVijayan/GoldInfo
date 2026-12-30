# Translations

English, Tamil and Hindi. The text is in `src/i18n/`; `english.json` is the source and a missing key shows English.

- Fixed text: `tr("Component.key")`, or `trx` when it contains markup.
- Server messages and config labels: `tv(text)` matches them against the English templates. **If a backend message is added or reworded, update `english.json` and both translations.**
- AI Overview text and news headlines are not translated.
