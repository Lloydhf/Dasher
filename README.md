# DASHER — Rush 0.11.4

A Roblox parkour racing prototype built around **Dash + Double Jump** and short, forward-moving courses. The current pilot, **Crystal Run**, combines precision blocks, a crystal cave, disappearing platforms, a moving platform and alternative routes across five sections.

**New in 0.11.4:** after clearing all five sections, land anywhere on the final platform or cross its full-width front stripe in the forward direction while airborne to finish. Single-map rounds now have a five-second wait without a vote panel; the finish card marks **NEW BEST!** and respects reduced-motion settings.

**Concept, game design and creative direction: Kuzey (Lloydhf).** Implementation, testing, build tooling and documentation include OpenAI Codex assistance. [Design case study](docs/PORTFOLIO.md) · [Türkçe rehber](BASLA.md) · [Verification](docs/TESTING.md)

![Actual Crystal Run gameplay with Dash and Double Jump controls](assets/screenshots/crystal-run.png)

*Actual Rush 0.11.2 gameplay, captured on 4 November 2026. These images predate the 0.11.4 finish changes. [Welcome screen](assets/screenshots/welcome.png) · [Capture provenance](assets/screenshots/README.md).*

## Try the current build

Download and extract **[Dasher-Studio.zip](Dasher-Studio.zip)**. Open **Dasher.rbxlx** in Roblox Studio, press **Play**, then select **PLAY** on the game's welcome screen. No external Studio plugin, API key or paid asset is required.

This is a **local development/playtest release**, with a roster for up to ten racers. Current live Roblox availability has not been verified. Opening the file or updating this repository does not publish the experience.

## Current design

- **One Crystal Run pilot:** 33 main-route jumps and 14 alternative-route jumps. The main route can be finished with base abilities, without buying upgrades.
- **Dash:** Q, in the movement direction or the camera's horizontal direction when stationary. Base cooldown is **3 seconds**.
- **Double Jump:** release Space and press again while airborne. It permits one extra jump per airborne sequence and requires both a landing and **4 seconds** since its previous approved use. Falling or resetting does not skip that cooldown.
- **Short rounds:** a 90-second configured race limit, 3-second start countdown and five sequential sections. Falling returns the player to the start; section progress is not a respawn checkpoint.
- **Less waiting:** the single-course intermission lasts 5 seconds and hides voting. Players already walking in the lobby keep their position when the next intermission begins.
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

Run `python tools/build_release.py` to validate map geometry and rebuild **Dasher.rbxlx** from this repository. [Verification](docs/TESTING.md) separates repeatable source/package checks from the retained Studio runs and records the exact build fingerprint.

The retained **22 November 2026** report records two automated, single-player Studio runs at base ability levels: **51.92 seconds** with an airborne Dash across the stripe, and **53.07 seconds** with a corner landing. Both cleared all five sections and received one finish reward, without unexpected resets. These are technical checks, not new-player observations. [Evidence and limits](docs/TESTING.md).

Real ten-player sessions, human difficulty/retention testing, physical phone/controller input, live saving and complete native traversal of the alternative routes remain to be tested. The separate [onboarding research proposal](https://github.com/Lloydhf/game-design-research) has not been implemented as an A/B experiment here.

The earlier tower game is preserved in [Ascent 0.7 history](docs/history-v0.7/INDEX.md). [October promotional artwork](assets/branding/README.md) depicts that older Updraft concept, not the current Rush build. Roblox built-in resources remain subject to Roblox terms; this repository does not currently grant an open-source license.
