# Rush design and source guide

Rush 0.11.4 has one active map: Crystal Run. Its five sections combine individual stepping blocks, cave jumps, a disappearing bridge, a moving crystal and a Dash gap. Main-route and branch choices share five required landing gates.

After all five sections, landing anywhere on the final deck or crossing its full-width front stripe in the forward direction while airborne completes the race. An airborne crossing outside the stripe does not award a finish, but a subsequent corner landing on the deck can. The intended result is that reaching the visible destination matches the player's expectation; first-player testing is still needed to assess that clarity.

`tools/maps/crystal_run.py` defines the layout. `tools/geometry.py` and `tools/physics.py` describe authored surfaces and analytic movement bounds. `tools/world.py` assembles the editable course and lobby. `tools/build_release.py` validates and embeds the source into the place.

`src/shared/SkillRules.luau` calculates bounded ability stats and upgrade prices. The server snapshots those stats at race entry, validates requests and owns rewards. The client provides input, animations and HUD feedback. `ProfileStore` preserves coins, ownership and upgrade levels, archives obsolete course records and separates current personal times by loadout. Cosmetic effects, titles and finish effects remain separate from movement upgrades.

With one map, the intermission names Crystal Run, hides voting and lasts five seconds before the three-second countdown. The ten-second vote remains available for a future pool with multiple candidates. Players already in the lobby retain their position when another intermission starts.

The finish card marks a personal record with **NEW BEST!**. Its checkered-flag animation respects the reduced-motion setting, which shows the result card directly.

The lobby retains NPC dialogue, menus, inventory, daily/weekly progression and spectating. The published server capacity still requires separate configuration. No Robux product is enabled.

For the motivation behind the changes, see [PORTFOLIO.md](PORTFOLIO.md). For exact controls and tuning, see [BASLA.md](../BASLA.md). The original [Ascent 0.7 source](https://github.com/Lloydhf/Dasher/tree/e6150eaf6125dfd0069d0fd655bba872c3074a18) remains in Git history.
