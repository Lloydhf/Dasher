# Dasher — iterating toward a shorter race

**Kuzey (Lloydhf) owns the concept, game design and creative direction.** OpenAI Codex assisted with coding, debugging, testing, build tooling and documentation. The current screenshots are actual local gameplay. Older AI-generated artwork is identified as historical promotional material.

## The design change

Dasher's earlier Ascent build focused on long vertical towers and one Updraft. The current Rush pilot moves forward through one shorter course, using **Dash and Double Jump**. Kuzey requested this change to explore faster races, varied blocks, caves, alternative routes and earned ability progression before building additional maps.

Crystal Run has five sections, with 33 main-route jumps and 14 branch jumps. Its main route is designed to work at base ability levels. Falls return the player to the beginning, while a 90-second race limit keeps attempts short.

![Current Crystal Run course](../assets/screenshots/crystal-run.png)

*Local Studio screenshot captured on 4 November 2026; not a generated concept image.*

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

## A concrete iteration

After the first Dash + Double Jump version, Kuzey reported that Double Jump could be used too frequently, ability controls took too much room, reward notifications collided with the HUD and the route's platforms felt too large. Version 0.11.1 added the cooldown, smaller controls and more precise stepping blocks.

The next review targeted the last stretch and finish presentation. Version **0.11.2** moved the finish **48 studs closer**, removed two jumps, removed the rank/progress display and reduced the summary to at most **310 × 116 pixels**. Opening the summary hides the side helpers and ability HUD; opening a menu closes the summary.

These decisions follow direct design review and automated feasibility checks. They are not evidence of improved retention or a controlled player-study result.

## Evidence and next work

The original 1 November Studio report records the current main route completed at base stats in 53.02 seconds with no unexpected reset. The current build and fixture still match that report's production fingerprint. On 4 November, a clean source rebuild and **314 offline checks** passed, and all eleven embedded scripts matched the shipped source. [Testing details](TESTING.md) explain the limits, including the unavailable original raw log.

The next useful evidence is a recorded session with new players: where they fail, whether they discover the branch routes, how they use both abilities, how upgrades change the race and whether they choose another attempt. Real ten-player behavior, mobile/controller hardware and live saves need separate checks.

The earlier [Ascent 0.7 case study](history-v0.7/PORTFOLIO.md) remains available to show the design's evolution.
