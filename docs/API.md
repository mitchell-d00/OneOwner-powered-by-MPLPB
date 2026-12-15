# OneOwner API and AI-guided projects

OneOwner is the everyday workspace for collecting, organizing, revising and using your information. You can use its interface or have your usual AI guide you through building your own project. The pinned Combined MPLPB engine decides source support, source eligibility, revisions and backup validation in both routes.

## Ordinary AI chat apps

Open **Use with your AI**. Copy or download its starter instructions into ChatGPT, Grok, Copilot, Meta AI, Claude, Gemini or another assistant, then describe your goal. The same plain text works without provider-specific prompts, a model subscription built into OneOwner or an API key. File upload and paste support depend on the chosen client.

For working context, export the selected conversation's handoff or local working notes from **Hub**. These are unverified working records with no inherited permissions. An assistant can help plan collections, suggest organization and explain the next UI action. Review those proposals, perform the action and check its actual result in OneOwner.

A source packet is an additional explicit download of one selected page. Native **external** delivery eligibility is checked again when it is read. The original import contract marks captured pages as withheld from external delivery; those pages cannot be shared through this API. The source picker may therefore be empty. The guide and Hub working-note exports remain available. Do not invent source URLs or use a source backup as permission to bypass an external-delivery hold.

OneOwner never sends these packets to a provider automatically. Review any file before sharing it. Assistant text and proposed answers remain unverified until a fresh native cited Ask result supports a claim. A handoff does not restore hidden AI context or prove that an action was executed.

## Tool-enabled clients: page-local API v1

When the app is ready, `window.OneOwner` exposes its versioned interface in the same browser page. A tool-enabled assistant needs actual authorized browser access to call it. Ordinary hosted chat sessions cannot reach your local storage merely from a website URL. No public remote-control endpoint, universal provider connector or authentication bypass is implied.

Discovery: [oneowner.json](../.well-known/oneowner.json) and [llms.txt](../llms.txt).

```js
OneOwner.info(); // API schema and active pinned engine
const collections = await OneOwner.collections();
const corpus = collections.find(x => x.key.startsWith('mind-')).key;
await OneOwner.ask('Your supported question', {corpus});
await OneOwner.chat('guide me', {corpus, allowNetwork:false});
await OneOwner.pages({corpus});
await OneOwner.readPage('EXACT_NATIVE_PATH.html', {corpus});
await OneOwner.exportCollection(corpus);
// Explicit writes use the original native engine:
await OneOwner.createCollection('My project');
await OneOwner.importSource({corpus, title, url, text});
await OneOwner.restoreCollection(backup);
// Explicit single-page share; native external policy still applies:
await OneOwner.handoff({corpus, path:'EXACT_NATIVE_PATH.html'});
OneOwner.guide();
```

`ready`, `collections`, `ask`, `chat`, `pages`, `readPage`, `createCollection`, `importSource`, `exportCollection`, `restoreCollection`, `handoff`, `guide`, `info`, `checkUpdates`, `updateStatus` and `watchUpdates` are the v1 methods. Ask returns the adapter's supported/refusal/ambiguity result with the original native decision trace. Chat returns the native chat envelope unchanged. Neither a model response nor a source-inspection packet can be promoted to supported evidence by this interface.

Calls require an explicit collection where relevant. The page-local API is part of your existing local browser authority; it is not authorization for another person or service. No provider secrets or service access token are exposed by this API.

## Public upstream update checks

**Updates & API** shows the active engine pin and the last observed public upstream revision. **Check for updates now** makes a read-only HTTPS request to GitHub's public commits API. No user records, chats, credentials or source text are sent. No token is needed for the public endpoint.

Enable the visible switch to check every five minutes while the app is visible. Checks resume on becoming visible or regaining connectivity. This is best-effort polling, not a push subscription or work while the app is closed. The preference is separate from source storage and initially off. Offline, invalid responses and GitHub rate limits are shown explicitly; a prior successful observation remains dated, never silently promoted to current.

```js
await OneOwner.checkUpdates();
OneOwner.updateStatus();
OneOwner.watchUpdates(true);  // explicit recurring public-network consent
OneOwner.watchUpdates(false);
```

A different repository revision is an update to review, not proof of a compatible engine or a newer deployed OneOwner build. Checks do not download, execute or hot-swap upstream code. Adopting a new pin requires the original engine tests, product/ZIP/WASM/browser checks and separate publishing workflow.

## Portable data and optional AI service

**Backup & restore** exports one source collection with native validation and non-overwriting restore. It excludes Chat transcripts, Hub records, credentials and browser settings. Export Chat and Hub separately. Browser storage remains origin/profile specific; this is not automatic cloud sync.

The separately configured [optional assistant service](../assistant/README.md) adds per-message AI and broader web search. That service needs operator setup and provider credentials. It is not needed for native OneOwner, guide packets, page-local API use or public update checks.
