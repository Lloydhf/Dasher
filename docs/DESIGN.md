# DASHER · Course and movement design

## Circuit 0.13 · local development snapshot

Each course offers eight ordered sectors with alternate lines. A race fall restarts the runner at the beginning while the clock keeps running. Practice returns the runner to the last sector reached. Reaching the final deck or crossing its front edge in the air finishes the run after all eight sectors have been credited.

The player chooses one primary before the countdown. Dash crosses horizontal gaps, Double Jump gives a second airborne impulse, Glide slows a descent and Wall Jump pushes off a suitable surface. A second, contextual control uses a grapple anchor, grips an eligible ledge or slides when grounded. Stock loadouts let runners compete with the same equipment. Personal ghosts match the course, selected primary, movement rules and upgrade levels.

- **Crystal Run, 910 studs.** Quarry steps, rope bridges, beams and a prism portal reward precise landings and route memory.
- **Spillway, 871 studs.** A rising flood changes the risk of the low route. The high catwalk, evacuation cable, pipe surfaces and conveyor give the runner alternatives.
- **Beat Foundry, 849 studs.** Light and music share a beat. Solid side keys and a spring across the drum islands offer different ways to reach the final sweep.

Sprint, Practice, Time Trial, Knockout, Daily Challenge, Circuit Cup and Remix use these tracks with different rules. In Map Workshop a player selects the obstacle for each of eight sectors, previews the layout and can vote on another designer's entry. A voted winner can join the next week's public map pool. Seasonal trails, emotes and titles give players something to earn alongside times.

Development paused on 10 December 2026. The open design questions are how smoothly a full race runs on players' devices and whether the new route choices feel satisfying over repeated runs. [Case study](PORTFOLIO.md) · [Verification](TESTING.md)

## Rush 0.11.4 · source and build available in this repository

Rush 0.11.4 has one active map: Crystal Run. Its five sections combine individual stepping blocks, cave jumps, a disappearing bridge, a moving crystal and a Dash gap. Main-route and branch choices share five required landing gates.

After all five sections, landing anywhere on the final deck or crossing its full-width front stripe in the forward direction while airborne completes the race. An airborne crossing outside the stripe does not award a finish, but a subsequent corner landing on the deck can. The intended result is that reaching the visible destination matches the player's expectation; first-player testing is still needed to assess that clarity.

`tools/maps/crystal_run.py` defines the layout. `tools/geometry.py` and `tools/physics.py` describe authored surfaces and analytic movement bounds. `tools/world.py` assembles the editable course and lobby. `tools/build_release.py` validates and embeds the source into the place.

`src/shared/SkillRules.luau` calculates bounded ability stats and upgrade prices. The server snapshots those stats at race entry, validates requests and owns rewards. The client provides input, animations and HUD feedback. `ProfileStore` preserves coins, ownership and upgrade levels, archives obsolete course records and separates current personal times by loadout. Cosmetic effects, titles and finish effects remain separate from movement upgrades.

With one map, the intermission names Crystal Run, hides voting and lasts five seconds before the three-second countdown. The ten-second vote remains available for a future pool with multiple candidates. Players already in the lobby retain their position when another intermission starts.

The finish card marks a personal record with **NEW BEST!**. Its checkered-flag animation respects the reduced-motion setting, which shows the result card directly.

The lobby retains NPC dialogue, menus, inventory, daily/weekly progression and spectating. The published server capacity still requires separate configuration. No Robux product is enabled.

For the motivation behind the changes, see [PORTFOLIO.md](PORTFOLIO.md). For exact controls and tuning, see [BASLA.md](../BASLA.md). The original [Ascent 0.7 source](https://github.com/Lloydhf/Dasher/tree/e6150eaf6125dfd0069d0fd655bba872c3074a18) remains in Git history.
