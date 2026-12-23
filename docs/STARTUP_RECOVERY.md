# Startup and saved-data recovery

Reviewed: 2026-12-23.

OneOwner requires its verified MPLPB runtime, browser storage and an exclusive writer lock before pages or answers become available. A failed startup is a terminal blocked state; it is not a running ledger. The collection header now says **Startup blocked**, and **Retry startup** reloads the same page without clearing storage.

- **Denied storage:** use a regular browser tab with storage allowed for this site, then retry. The actual browser permission must be corrected on the device.
- **Full storage:** free space without deleting this site's saved pages and chats, then retry.
- **Another app tab:** Combined MPLPB and OneOwner on the same origin share a save and writer lock. Close the other app tab, then retry here.
- **Startup timeout:** the interface stops waiting after two minutes and offers the same safe retry. The original engine must still pass its own readiness checks.

Do not clear website data as a troubleshooting shortcut. This can erase saved ledgers, transcripts and Hub records. No source gate, storage requirement or engine rule is bypassed by retry. The product preserves the pinned upstream engine and optional network permissions.

The storage detail is probed only after a reported storage failure, using a unique disposable diagnostic key. Messages and instructions are rendered as text. The main collection picker remains disabled while startup is blocked. A diagnostic does not grant a new permission or claim a save succeeded.

Developer-authored Chromium controls cover denied/full storage and a real retry-to-runtime after access returns in isolated profiles, preserving a pre-existing marker. These are not an iPad/WebKit qualification or an independent human usability study. The supplied screenshots identify the failure category, but the exact iPad policy/quota cause is not established by the desktop reproduction.

Run `node tests/startup.test.cjs` and `python tests/browser_startup_oneowner.py --html index.html --output startup-report.json`. The regular product/API/backup journeys and original engine qualification remain separate checks.
