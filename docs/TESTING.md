# DASHER · Verification by build

## Circuit 0.13 · local Studio build, 10 December 2026

All three courses completed with a single Studio avatar driven by test input. The times below are individual recorded runs.

| Course | Mode | Run | Detail |
| --- | --- | ---: | --- |
| Crystal Run | Race | 81.496 s | Eight sectors, one Dash, zero resets and one ranked finish. |
| Spillway | Race | 70.414 s | Eight sectors, a zipline ride and zero primary skill activations. |
| Beat Foundry | Practice | 80.047 s | Eight sectors and one intentional restart to check the practice checkpoint. |

The earlier Beat Foundry failure was reproduced in Relay 0.12. On Circuit, the same airborne line at the last gate completed once in Race and completed in Practice without a ranked reward. Independent checks covered the spring pad, conveyor and portal. [Course results](circuit-0.13/courses.json)

The final local package passed 549 geometry checks and 213 package checks. All 30 runtime scripts compiled. The package opened in a normal Studio Play session with a visible loadout selector, an avatar and eight gates for each official course. [Final Studio startup and package fingerprint](circuit-0.13/release-smoke.json)

Additional Studio tests covered matching and mismatched ghost loadouts, a winning workshop course entering map voting, its eight-sector traversal, and weekly rewards under a simulated date change. Ten entrants were simulated for round scheduling. Real ten-player races, physical phone/controller input, live cross-server saves and reserved-server transfers still need field testing. Frame-rate and retention improvements have not been established.

## Rush 0.11.4 · downloadable package

The files and hashes below describe the [Rush 0.11.4 package snapshot](https://github.com/Lloydhf/Dasher/blob/4061e802cdfb7cdb64732a7cf3c8993295d0d422). The root manifests are the file lists shipped with that snapshot.

## Offline publication checks — 10 December 2026

The current source and Studio package carry Rush **0.11.4**. A clean staged rebuild reproduced the canonical place byte for byte. The production place is **1,696,566 bytes**, with SHA-256:

`ecf011de63c6d76c7e00f996af80553cc61f8b33b03c78fbdf4b4c3b959186af`

| Check | Result | Scope |
| --- | ---: | --- |
| Rule/profile suite | 122 passed | Actual shared and profile code with deterministic in-memory Roblox service doubles |
| Map/physics validation | 133 passed | Main and branch geometry, base-stat reachability, avatar arcs, sequential gates and finish placement |
| Package validation | 74 passed | Production structure, absence of shipped QA instances/flags, source comparison and compilation |
| Embedded Luau sources | 11 matched and compiled | Exact comparison after XML newline normalization; raw source hashes retained |

These **329 offline checks** do not run Roblox physics or contact a live DataStore. [Run them locally](../tests/README.md). The machine-readable reports are [rules](server-rules-results.json), [map](map-validation.json), [package](package-validation.json) and [publication verification](PUBLICATION-VERIFICATION.json).

## Retained Studio evidence — 22 November 2026

[native-validation.json](native-validation.json) records two automated, single-player Studio sessions against the production SHA above. Both used normal character physics, production ability requests and base ability levels.

| Finish route | Recorded checks | Recorded race time | Result |
| --- | ---: | ---: | --- |
| Airborne Dash across the outer part of the front stripe | 86 | 51.92 seconds | Five ordered sections, one finish reward, zero unexpected resets |
| Approach outside the stripe, then land on the deck corner | 87 | 53.07 seconds | Outside aerial crossing rejected; valid landing awarded one finish after five sections, zero unexpected resets |

The report also records the visible result card, the **NEW BEST!** title, single-map waiting without voting, lobby-position preservation and finish feedback with reduced motion enabled or disabled. It includes a time-limit return and a compact-card preview. These observations concern the recorded sessions; they do not establish human understanding or behavior on physical phones/controllers.

The public report anonymises **two player display strings**. The original local source report remains intact, and this redaction does not alter the production place. Raw Studio logs and temporary automation drivers are not shipped.

On **10 December**, both retained logs were re-parsed with the original collector in dry-run mode after matching their collection-time hashes. One log had later text appended; its exact original snapshot was recovered from the matching prefix. The retained corner-test fixture also matched the production sources and geometry. The older airborne-Dash fixture bytes were not independently revalidated during this refresh.

No new Studio session was run for this GitHub publication. The November sessions remain dated evidence; the December offline checks do not repeat their native gameplay or UI observations.

## Earlier 0.11.2 evidence

The **1 November 2026** Studio run recorded **81 checks**, a **53.02-second** base-ability route and no unexpected reset. The **4 November** publication refresh recorded **108 rule/profile, 133 map/physics and 73 package checks**, totaling **314**, with eleven embedded sources matched and compiled. Those results concern 0.11.2 and must not be attributed to a new run of 0.11.4. The [original verification record](https://github.com/Lloydhf/Dasher/blob/6e76940cf8486d0f877eab8eb3a4beed8d68a58f/docs/TESTING.md) remains in Git history, including its original-log availability limitation.

## Remaining checks

Real ten-player racing, external human playtests, physical phone touch/controller input, live persistence and full native traversal of alternative routes are still outstanding. Branch jumps have analytic physics coverage. No live deployment, purchase-receipt fulfillment or player-retention outcome is claimed. Robux purchases remain disabled. The proposed onboarding A/B study has not been implemented here.

## Screenshots

The [welcome and course images](../assets/screenshots/README.md) were captured on **4 November 2026 in Rush 0.11.2**. They document that version's presentation and predate the 0.11.4 finish changes. Their capture dates and provenance remain unchanged.
