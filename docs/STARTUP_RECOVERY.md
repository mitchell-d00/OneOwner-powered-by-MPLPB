# Startup and saved-data recovery

Reviewed: 2026-12-23.

The standalone browser build of OneOwner requires its verified MPLPB runtime, native IndexedDB ledger storage and an exclusive writer lock before pages or answers become available. A failed native startup is a terminal blocked state; it is not a running ledger. **Retry startup** reloads the same page without clearing storage.

- **Interface storage unavailable:** localStorage holds product settings, drafts, Hub records and conversation indexes. Failure of that API is separate from the native ledger. The corrected upstream transport attempts its real native save check and the product shows a persistent warning. Settings/Hub/index writes may fail; export important conversations before closing. Automatic conversation-list recovery is not guaranteed in this state. An index warning is not a successful Hub save.
- **Native ledger storage failed:** the ledger remains blocked. Technical details identify the runtime/restore/write stage and original error. A browser quota exception alone does not establish that the physical device is full.
- **Another app tab:** Combined MPLPB and OneOwner on the same origin share a save and writer lock. Close the other app tab, then retry here.
- **Startup timeout:** the interface stops waiting after two minutes and offers the same safe retry. The original engine must still pass its own readiness checks.

Do not clear website data as a troubleshooting shortcut. This can erase saved ledgers, transcripts and Hub records. No source gate, storage requirement or engine rule is bypassed by retry. The product preserves the pinned upstream engine and optional network permissions.

The product consumes the canonical transport's diagnostic status; it does not replace its storage or reader rules. With older transports, an optional unique-key interface probe only diagnoses that API and does not establish native IndexedDB health. Messages and instructions are rendered as text. The main collection picker remains disabled while native startup is blocked. A diagnostic does not grant a permission or claim a save succeeded.

Developer-authored controls distinguish actual localStorage quota exhaustion from injected interface and ledger API failures. They exercise native saves/readback across reload, product Chat with an explicit index-save warning, marker retention and writer exclusion. A supported hosted WebKit run is separate from Chromium and from physical-device qualification. Presence of a test script does not establish a passing result. Earlier first failures and source pins remain retained.

Run `node tests/startup.test.cjs` and `python tests/browser_startup_oneowner.py --html index.html --output startup-report.json`. The regular product/API/backup journeys and original engine qualification remain separate checks.
