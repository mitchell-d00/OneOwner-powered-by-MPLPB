# Browser storage-boundary candidate

Reviewed: 2026-12-23. Candidate evidence, not deployed acceptance.

The previous native transport required localStorage before attempting the actual IndexedDB-backed ledger. Real localStorage quota controls reproduced a whole-app block in both public apps while an independent IndexedDB write/reopen/read succeeded.

OneOwner now pins canonical engine/transport1eeddca4a0e1a5f7d2323e93f6dbff2da0069bff. Native IndexedDB restore/write and single-writer checks remain required. A separate interface-store failure shows a persistent warning: settings, conversation links and Hub records may not save; important conversations should be exported. Native transcript persistence does not establish a successful Hub/index save. The product's initial draft read is guarded so an unavailable interface store does not crash native Chat. Native Python ownership, eligibility and ledger code are not replaced.

The pin also includes previously reviewed opt-in Argus effort coordination from Combined. The intervening native changes are in advanced effort/CLI and UI coordination; Standard remains default. Full upstream compatibility/archive qualification is required for the new pin. Historical8783419 evidence is unchanged.

Local results:14Python tests and all Node test files passed; the original native embedding oracle passed all five checks. Six Chromium storage controls passed on the exact new-pin root HTML, including actual product Chat with an explicit index-save warning, native collection/transcript retention after reload by explicit IDs, a preserved marker, writer exclusion and Retry recovery. Automatic conversation-index resume is not claimed when interface storage is unavailable. The existing24-check current-product/API/backup journey passed.

First results remain in response.zip: the first mobile Chat test could not click inside a collapsed Menu, and the first current-product run lacked the requested browser executable. Those are retained as FAIL/INCOMPLETE, not rewritten as application successes. The corrected commands/steps produced the later passes.

The canonical runtime's first supported Linux WebKit26.0 six-case run passed at sourceb375ddd9470aac0872e2e1de527bc39040ca31a9 (Actions51368995211). Source1eeddca4 adds the mobile-menu test step and coordination updates, without changing that runtime behavior. Exact final-head WebKit is rerunning. A separate OneOwner WebKit archive job is configured and pending, not claimed passed. Linux WebKit is not physical iPad qualification.

Full hosted original-engine/archive/WASM/browser/2000-message checks, final-head WebKit and separate merged-site readback remain required before release. Supplied private screenshots, device settings and shared-profile data are not published. The exact OS/browser cause of any individual interface-store failure remains unresolved; this corrects a demonstrated startup dependency and false device-capacity inference.
