# Rush 0.11.2 verification

## Offline refresh — 4 November 2026

The source package and Desktop delivery match their original manifest. A clean staged rebuild using `python tools/build_release.py` reproduced the exact shipped place:

`fdbd6571df63d4caf18017f65f92a969ddf5e53ddbdce87789fb11e881b10c4c`

| Check | Result | Scope |
| --- | ---: | --- |
| Rule/profile suite | 108 passed | Actual shared and profile code with deterministic in-memory Roblox service doubles |
| Map/physics validation | 133 passed | Main and branch geometry, base-stat reachability, avatar arcs, sequential gates and finish placement |
| Package validation | 73 passed | Production structure, absence of shipped QA instances/flags, source comparison and compilation |
| Embedded Luau sources | 11 matched and compiled | Exact comparison after XML newline normalization; raw source hashes retained |

These **314 checks** do not run Roblox physics or contact a live DataStore. [Run them locally](../tests/README.md). The machine-readable reports are [rules](server-rules-results.json), [map](map-validation.json), [package](package-validation.json) and [refresh verification](PUBLICATION-VERIFICATION.json).

## Retained native evidence — 1 November 2026

[native-validation.json](native-validation.json) is the report shipped with the source package, bound to the production SHA above and fixture identity `rush011-28fdf3b6d8`. It records one Studio player's main-route traversal using normal Humanoid movement and the production ability-request path: **81 checks**, **53.02 seconds**, five sections, both abilities, a real finish reward and **zero unexpected resets**.

The report also records the actual finish summary and desktop, phone-preview and narrow-screen layouts. Phone/narrow finish cards reused the real recorded result; they were not additional race wins. This shorter-finish/UI pass does not claim a new native purchase or cooldown test.

During this refresh, the retained QA fixture hash was checked, its gameplay sources were compared with the production sources and its non-script geometry matched the current place. **The original raw Studio log is no longer present locally**, so its events could not be independently re-collected. The published report is retained evidence from the original task, not a new native test. No Studio session was started during the GitHub refresh.

## Remaining checks

Real ten-player racing, external human playtests, physical phone touch/controller input, live persistence and full native traversal of alternative routes are still outstanding. Branch jumps have analytic physics coverage. No live deployment, purchase-receipt fulfillment or player-retention outcome is claimed. Robux purchases remain disabled.

## Screenshots

The [welcome and course images](../assets/screenshots/README.md) are existing application captures from 4 November. They document the current presentation, not the successful completion of a new gameplay test.
