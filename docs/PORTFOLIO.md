# Dasher — iterating toward a shorter race

**Kuzey (Lloydhf) owns the concept, game design and creative direction.** OpenAI Codex assisted with coding, debugging, testing, build tooling and documentation. The included screenshots are actual local gameplay from Rush 0.11.2. Older AI-generated artwork is identified as historical promotional material.

## The design change

Dasher's earlier Ascent build focused on long vertical towers and one Updraft. The current Rush pilot moves forward through one shorter course, using **Dash and Double Jump**. Kuzey requested this change to explore faster races, varied blocks, caves, alternative routes and earned ability progression before building additional maps.

Crystal Run has five sections, with 33 main-route jumps and 14 branch jumps. Its main route is designed to work at base ability levels. Falls return the player to the beginning, while a 90-second race limit keeps attempts short.

![Crystal Run in the 4 November Rush 0.11.2 build](../assets/screenshots/crystal-run.png)

*Local Studio screenshot captured on 4 November 2026. It predates the 0.11.4 finish changes; it is not a generated concept image.*

## Decisions and tradeoffs

| Decision | Intended effect | What still needs player feedback |
| --- | --- | --- |
| Dash plus one airborne Double Jump | Give short gaps and cave passages different movement choices | Whether both actions and their cooldowns are readable under pressure |
| Four-second Double Jump cooldown survives a reset | Prevent repeated resets from bypassing the movement budget | Whether the remaining wait feels fair after a fall |
| Smaller blocks, direction changes and height variation | Increase precision within a compact course | Whether the opening difficulty works for new players |
| One pilot map before expanding the map pool | Concentrate iteration on one complete loop | Which route mechanics deserve another course |
| Earned ability upgrades apply next round | Add progression without changing a run's stats mid-race | Whether different skill levels feel fair in a shared race |
| Records separated by ability levels | Keep personal-time comparisons tied to the same stats | How clearly players understand the record categories |
| Compact ability squares and a smaller finish summary | Leave the course visible and reduce overlapping feedback | Readability on real touchscreens and unusual aspect ratios |
| Finish on a final-deck landing or a forward crossing of its front stripe | Make the visible destination agree with the race result | Whether new players recognize the finish without explanation |
| Five-second wait with no vote for the single map | Remove a choice that has no alternative | Whether the time between attempts feels appropriate |
| Record badge and reduced-motion finish feedback | Make a personal best readable while respecting animation preferences | Whether the result remains clear with either motion setting |

## A concrete iteration

After the first Dash + Double Jump version, Kuzey reported that Double Jump could be used too frequently, ability controls took too much room, reward notifications collided with the HUD and the route's platforms felt too large. Version 0.11.1 added the cooldown, smaller controls and more precise stepping blocks.

The next review targeted the last stretch and finish presentation. Version **0.11.2** moved the finish **48 studs closer**, removed two jumps, removed the rank/progress display and reduced the summary to at most **310 × 116 pixels**. Opening the summary hides the side helpers and ability HUD; opening a menu closes the summary.

The **0.11.4 finish iteration** connects completion to the final platform: after five ordered sections, the player can land on the deck or Dash forward across its full-width front stripe while airborne. Approaching outside the stripe does not finish the race until the player lands on the deck. A **NEW BEST!** label and motion-aware finish cue support the result. Single-map voting is also removed, and lobby bystanders keep their position between rounds.

These decisions follow direct design review and automated feasibility checks. They are not evidence of improved retention or a controlled player-study result.

## Evidence and next work

The retained **22 November 2026** Studio report covers the 0.11.4 finish behavior in two automated, single-player runs: **51.92 seconds** for an airborne Dash finish and **53.07 seconds** for a corner landing. Each run used base ability levels, cleared the five sections, awarded one finish and recorded no unexpected reset. [Testing details](TESTING.md) separate this recorded evidence from the current offline publication checks.

The earlier **1 November** 53.02-second run and **4 November** 314 offline checks concern **0.11.2**. Their [dated verification record](https://github.com/Lloydhf/Dasher/blob/6e76940cf8486d0f877eab8eb3a4beed8d68a58f/docs/TESTING.md) remains available in Git history.

The next useful evidence is a recorded session with new players: where they fail, whether they discover the branch routes, how they use both abilities, how upgrades change the race and whether they choose another attempt. Real ten-player behavior, mobile/controller hardware and live saves need separate checks.

The earlier [Ascent 0.7 case study](history-v0.7/PORTFOLIO.md) remains available to show the design's evolution.
