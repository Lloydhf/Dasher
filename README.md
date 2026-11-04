# DASHER — Rush 0.11.2

A Roblox parkour racing prototype built around **Dash + Double Jump** and short, forward-moving courses. The current pilot, **Crystal Run**, combines precision blocks, a crystal cave, disappearing platforms, a moving platform and alternative routes across five sections.

**Concept, game design and creative direction: Kuzey (Lloydhf).** Implementation, testing, build tooling and documentation include OpenAI Codex assistance. [Design case study](docs/PORTFOLIO.md) · [Türkçe rehber](BASLA.md) · [Verification](docs/TESTING.md)

![Actual Crystal Run gameplay with Dash and Double Jump controls](assets/screenshots/crystal-run.png)

*Actual local Roblox Studio gameplay, captured on 4 November 2026. [Welcome screen](assets/screenshots/welcome.png) · [Capture provenance](assets/screenshots/README.md).*

## Try the current build

Download and extract **[Dasher-Studio.zip](Dasher-Studio.zip)**. Open **Dasher.rbxlx** in Roblox Studio, press **Play**, then select **PLAY** on the game's welcome screen. No external Studio plugin, API key or paid asset is required.

This is a **local development/playtest release**, with a roster for up to ten racers. Current live Roblox availability has not been verified. Opening the file or updating this repository does not publish the experience.

## Current design

- **One Crystal Run pilot:** 33 main-route jumps and 14 alternative-route jumps. The main route can be finished with base abilities, without buying upgrades.
- **Dash:** Q, in the movement direction or the camera's horizontal direction when stationary. Base cooldown is **3 seconds**.
- **Double Jump:** release Space and press again while airborne. It permits one extra jump per airborne sequence and requires both a landing and **4 seconds** since its previous approved use. Falling or resetting does not skip that cooldown.
- **Short rounds:** a 90-second configured race limit, 3-second start countdown and five sequential sections. Falling returns the player to the start; section progress is not a respawn checkpoint.
- **Small HUD:** compact square ability controls; the rank badge and progress bar were removed. The finish card hides helper buttons, ability controls and duplicate reward notifications while visible.
- **Social lobby:** welcome screen, vendor conversations, cosmetic shop, inventory, quests, XP/levels, spectating and rankings remain. Robux purchases are disabled.

Hold **R** for **1.1 seconds** to restart, use **Tab/H** for the menu and **E** near an NPC to talk. Controller and touch mappings are documented in the [Turkish guide](BASLA.md); physical-device testing remains outstanding.

## Earned progression

The Skills shop has three upgrades per ability, costing **75 / 150 / 250 coins**. Purchases take effect in the next race, so the current run's stats do not change mid-race.

| Stat | Base | Level 1 | Level 2 | Level 3 |
| --- | ---: | ---: | ---: | ---: |
| Dash cooldown | 3.0 s | 2.9 s | 2.8 s | 2.7 s |
| Double Jump upward velocity | 52 | 53 | 54 | 55 |

The Double Jump cooldown stays at four seconds. These earned upgrades affect movement; cosmetics remain visual. Personal records are separated by ability-level combination, and changed course geometry archives older records while retaining coins, cosmetics and upgrade levels.

## Inspect or rebuild

| Area | Files |
| --- | --- |
| HUD, input, menus, NPC dialogue and camera | `src/client/DasherClient.client.luau` |
| Race lifecycle, saving, rewards and moving terrain | `src/server/` |
| Ability rules, tuning, phase clock and reset hold | `src/shared/` |
| Editable geometry and single-course layout | `tools/world.py`, `tools/maps/crystal_run.py` |
| Build and repeatable checks | [Test instructions](tests/README.md) |

Run `python tools/build_release.py` to validate map geometry and rebuild **Dasher.rbxlx** from this repository. The **4 November 2026** GitHub refresh reproduced the shipped place byte-for-byte, matched and compiled all **11 Luau sources**, and passed **108 rule/profile, 133 map/physics and 73 package checks**.

The retained **1 November** Studio report records a **53.02-second** base-ability route, **81 checks** and no unexpected resets, plus desktop and simulated-phone UI checks. This refresh verified the retained fixture's source and geometry; its original raw log is no longer available locally for reparsing. No new Studio session was run. [Evidence and limits](docs/TESTING.md).

Real ten-player sessions, human difficulty/retention testing, physical phone/controller input, live saving and complete native traversal of the alternative routes remain to be tested. The separate [onboarding research proposal](https://github.com/Lloydhf/game-design-research) has not been implemented as an A/B experiment here.

The earlier tower game is preserved in [Ascent 0.7 history](docs/history-v0.7/INDEX.md). [October promotional artwork](assets/branding/README.md) depicts that older Updraft concept, not the current Rush build. Roblox built-in resources remain subject to Roblox terms; this repository does not currently grant an open-source license.
