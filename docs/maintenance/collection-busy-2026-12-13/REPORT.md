# Collection creation during busy chat · December 13, 2026

During the scoped license cleanup, the original head `f8dd262075e778faeccf7b9e4ef342242825e78c` passed product/archive checks but failed its unchanged 2000-message journey at 1600 completed messages. The failed-job-only retry also stopped at 1600. Original run: https://github.com/mitchell-d00/OneOwner-powered-by-MPLPB/actions/runs/49128090798 . Artifacts 16683276759 and 16685086356 preserve both attempts; the failed shard differed. The first retained screenshot shows the next collection name entered while the active collection remains the prior persona’s.

## Mechanism and first control result

The chat run guard returns immediately while busy. Collection creation inputs/buttons did not reflect that same state, allowing an apparently available action to be ignored during restoration or a native turn. Before implementation, the independently worded delayed-API DOM probe passed 6/8 checks: both busy-state checks failed. Freeze and test were committed separately before the fix. The first browser launch was blocked by the default sandbox’s socket restriction before any UI test; the enabled run intercepted the entire test origin and refused external requests.

## Bounded repair

The collection creation input and button now follow the existing busy state. They become available after restoration, a native turn or a validation error. The existing run guard, original engine, upstream pin, source authority and 2000-message dataset/acceptance are unchanged.

The identical DOM probe passed 8/8 after the fix. It uses delayed fake API calls with the real product scripts, so it is UI qualification, not a native-reader score. All 30 JavaScript and 11 Python product tests passed locally. The new DOM probe is added to the existing archive-first job; existing native/WASM/browser journeys and the full 2000-message gate still have to pass on the corrected head before merge. No hosted pass or deployed fix is claimed by this report.
