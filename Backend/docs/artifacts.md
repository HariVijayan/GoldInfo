# Market data and artifacts

"Artifacts" means two things here.

## Saved market data (on disk)

Downloads are kept in `artifacts/<period>/`: five CSV files (gold in USD per ounce and per gram, USD/INR, gold in INR per ounce and per gram) and `manifest.json` (fetch time and checksums).

- At startup a background thread fetches every period the screens offer (`1mo` to `max`) that is not saved. `5d` and `ytd` are saved on first request.
- A request uses a copy younger than 24 hours, else downloads and saves it. Only the two source files are read back; the others are recalculated.
- Every 24 hours the thread deletes expired copies. It never downloads. No cron job is needed.
- A damaged, edited or future-dated copy is ignored and downloaded again. A failed save never fails a request.
- If a refresh fails, the savings tabs use the last copy held in memory and say so.

Paths are built only from fixed period and file names, symbolic links are not followed, and cleanup removes only files the app writes. Checksums catch damage, not a person who can already write to the folder.

Prices can be up to 24 hours old. Delete `artifacts/` to force a fresh download.

## Run files (in responses)

Each run returns the data behind its results as CSV and text files inside `otherData.metadata`. They are built per request, can depend on user input, and are never saved on the server. Text from news feeds is escaped so a spreadsheet cannot run it as a formula.
