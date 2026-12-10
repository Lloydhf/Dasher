# DASHER · Designing a race worth trying again

**Kuzey (Lloydhf)** owns the concept, game design and creative direction. OpenAI Codex assisted with implementation, geometry, debugging, build tooling, testing and documentation.

## From one movement test to three courses

Rush 0.11.4 used one five-section course to test Dash and Double Jump, small landing targets and a finish that players could read at speed. In the local **Circuit 0.13** build, the design question changed. Can three courses give players genuinely different reasons to change direction, slow down or take a risk?

| Course | Decision on the course |
| --- | --- |
| Crystal Run | Take the quarry beams and bridge, or turn off the main line to use the prism portal. |
| Spillway | Commit to a short low channel as the water rises, or climb the longer upper route. |
| Beat Foundry | Read the light sequence and jump on the beat, or take the solid side keys and trade time for certainty. |

![The upper stairs and lower pipe route in Spillway](circuit-0.13/spillway.jpg)

*Local Studio view of Spillway in Circuit 0.13. Both routes are visible from the approach.*

## What a reported missed finish changed

A player could clear the last marker in Beat Foundry while airborne, cross the stripe and fall beyond the deck while the sector counter stayed at 4/5 in Relay 0.12. The problem was the uncredited final sector. Circuit checks the runner’s path across the ordered gates, then accepts the final landing or a forward crossing in the air. In the Studio regression run, Sprint recorded one ranked finish. Practice completed with zero ranked rewards. [Recorded comparison](circuit-0.13/courses.json)

## What the playtest established

All three eight-sector courses were completed in Studio using an avatar steered by an automated driver. One Spillway run used the zipline and finished with no primary ability. The personal ghost replayed a saved run on the next matching loadout. The community workshop also produced an eight-sector course that entered map voting and could be completed. [Test scope](TESTING.md)

**Status on 10 December 2026.** Kuzey liked the variety of the new routes and abilities. In his review, performance and the feel of racing still fell short of his target. Development is paused at this playable local build. Frame-time measurements on real devices and races with ten real players are still open. We have no measured retention result.

[Playable public Rush build](../README.md#try-the-current-build) · [Rush 0.11.4 case study](https://github.com/Lloydhf/Dasher/blob/4061e802cdfb7cdb64732a7cf3c8993295d0d422/docs/PORTFOLIO.md) · [Ascent tower iteration](history-v0.7/PORTFOLIO.md)
