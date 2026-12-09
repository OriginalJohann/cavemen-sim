---
type: plan
updated: 2026-12-08
---

# Implementation Plan: Cavemen AI Simulation

Status legend: [ ] open | [/] in progress | [x] done

## 1. Technology decision (confirmed)
- Python 3 + pygame (SDL2) for the GUI; urllib/httpx-compatible for the LLM;
  OpenAI-compatible API (local: LM-Studio, external: arbitrary).
- Deterministic simulation (rules), LLM only for agent decisions.
  LLM fallback: simulation continues without endpoint (offline latch in the client).
- NixOS via `flake.nix` / `shell.nix`; single-script installation `install.sh`.

## 2. Target structure
```
application/      Python package, formerly "cavemen/" (rename commit 488d7aa;
                  the app keeps the name Cavemen) – details see STRUCTURE.md
├── __main__.py     entry point + CLI (--headless N --no-llm)
├── config.py       central configuration (config.yaml + defaults)
├── simulation/     game_loop.py, rules.py
├── world/          generation.py, save_load.py  (max. 3 slots)
├── agents/         agent.py, prompts.py        (prompt <= 100 chars)
├── animals/        procedural animals/dinosaurs + weather
├── llm/            client.py, fallback.py
└── gui/            menu.py, renderer.py, hud.py
flake.nix / shell.nix / install.sh / config.yaml / STRUCTURE.md
```

## 3. Phases & tasks (all done – see progress log)
### Phase 0 – Foundation
- [x] P0.1 Create plan document (this file)
- [x] P0.2 flake.nix + shell.nix
- [x] P0.3 install.sh (check -> set up -> start, robust)
- [x] P0.4 Project skeleton + config.yaml
- [x] P0.5 STRUCTURE.md
### Phase 1 – Configuration & LLM
- [x] P1.1 config.py (thresholds; defaults mirror config.yaml)
- [x] P1.2 llm/client.py (OpenAI-compatible, timeout/retry + offline latch)
- [x] P1.3 llm/fallback.py (deterministic behavior without LLM)
### Phase 2 – World & storage
- [x] P2.1 world/generation.py (procedural, seed, cave, vegetation, water)
- [x] P2.2 world/save_load.py (JSON, 3 slots, overwrite protection via force flag)
### Phase 3 – Agents
- [x] P3.1 agent.py (HP/stamina/hunger/age, life-story profile)
- [x] P3.2 prompts.py (init prompt <=100 chars, runtime adaptation)
- [x] P3.3 Per-tick LLM decisions + validation/fallback
### Phase 4 – Non-AI actors & environment
- [x] P4.1 animals/ (mammoth, cave bear, wolf, triceratops; rules only)
- [x] P4.2 weather.py (weather cycle + time of day, effects)
### Phase 5 – Reproduction & tribe rules
- [x] P5.1 rules.py (newborns when <10 in the age window, death)
### Phase 6 – GUI
- [x] P6.1 renderer.py (top-down, pixel art ~16px, camera follow on the tribe)
- [x] P6.2 menu.py (new world / load / explicit overwrite / quit; ENTER=confirm)
- [x] P6.3 hud.py (agent panel + world bar)
### Phase 7 – Integration & tests
- [x] P7.1 Unit/smoke tests headless (tests/test_core.py, unittest green)
- [x] P7.2 End-to-end without LLM (fallback) verified: headless 600 + 3000 ticks stable
- [x] P7.3 Save/load roundtrip (incl. GUI autosave in the smoke test, tick-600 state valid)
- [x] P7.4 tmp/ cleanup after user confirmation of the commits – done: `./tmp/` no longer
      exists (venv/smoke/debug scripts removed; `tmp/` remains in .gitignore)

## 4. Assumptions (confirmed by the user, see chat)
1. Default LLM: LM-Studio `http://127.0.0.1:1234/v1`, model in config.yaml.
2. Simulation is tick-based; the LLM never blocks the sim (offline latch in the client).
3. Dinosaurs as procedural creatures in the animal rules system.
4. World storage: `~/cavemen_welten/` (configurable via config.yaml).
5. Python >= 3.10, pygame via Nix/pip (tested with pygame-ce 2.5.8 in a tmp venv).

## 5. Progress log
- Phases 0–7 implemented; all files exist and are runnable.
- Note on config values: The concrete numbers in `config.yaml` (among others berry yield/regrowth,
  window size, LLM port) mirror the results of later test/balancing runs of the software;
  older plan numbers are historical states from the implementation time and no longer current.
- Final balancing: animal cap 12→26 (config.yaml + defaults), animal speeds down
  (mammoth .3→.2, bear .4→.25, wolf .7→.45, triceratops .5→.3), hunt yield
  +25→+30 satiety per hit, prey search radius in fallback 15→48 tiles,
  rest condition hunger≥60→hunger≥80 (hunting is not interrupted),
  starting herd 4→8 animals. Result: tribe stable over 3000 ticks (7–9 of ≤10
  survive, no extinction), animal population constantly at the cap.
- Bug fixes GUI/LLM: menu got ENTER/KP_ENTER/SPACE as confirmation keys
  (previously mouse only) – without them starting via keyboard was impossible;
  LLMClient got an offline latch (`_offline`): after one complete timeout
  all further calls return `None` immediately → the simulation never blocks again,
  the fallback message appears exactly once per process.
- Verification: unittest suite green (T=0); headless `python -m application --headless
  N --no-llm` stable; GUI E2E with SDL_VIDEODRIVER=dummy: ENTER starts the simulation,
  autosave writes a valid world_1.json (tick 600), QUIT exits cleanly.
- Test environment: ./tmp/venv (Python 3.14 via Nix + pygame-ce); smoke/debug scripts
  in ./tmp/gui_smoke.py, ./tmp/dbg.py, ./tmp/check_save.py – part of the tmp cleanup (P7.4).
- Phases 8 & 9 implemented and verified (11.10.2026): Phase 8 = explicit berry patches
  (`worlds.gather.*` deterministic in world generation, ~14 bushes; harvest +9 satiety,
  regrowth ≈ 14 days; renderer points, HUD "Berries", save/load roundtrip and unit tests);
  Phase 9 = manual tribe setup between menu and simulation (`gui/setup.py`, WorldSetup):
  4 columns Name | Gender | Age | Prompt + count/start row, deterministically
  pre-filled; hard limits only on confirmation (name ≤ 8, prompt via clip(), age clamped
  to [5..70]); `Simulation.new_world(..., roster=None)` + `_spawn_from_roster`, legacy auto path
  unchanged. Verified: unit suite green, headless 600 ticks stable, GUI smoke goes cleanly
  menu → setup → simulation (SDL dummy driver) and exits without errors.
- Phase 15 GUI fixes done & verified (14.10.2026): sidebar vitals without overlap (vitals_bar_geometry, own line step per HP/STA/HUNGER bar, rendering clamped at the sidebar edge; redundant prompt display removed), setup scroll (mouse wheel with clamping + auto-scroll on arrow/TAB navigation + mouse hit test with scroll offset) and two-stage prompt editor (name list -> large input field per agent, wheel/PAGEUP-PAGEDOWN/arrow scroll clamped; ESC: editor->list, list->close). Additionally made pygame version-safe: Rect.move() instead of Rect+tuple and defensive unicode reading in setup.py (classic pygame 2.6.0 and pygame-ce); three related unit tests fixed. Suite 56/56 green via `nix run .#default -- -m unittest discover -s tests` (Python 3.12.7, pygame 2.6.0); docs README.md + STRUCTURE.md updated; simulation/world state/save format unchanged. (Pitfall: `"".isprintable()` is True in Python semantics – pure navigation keys without a unicode payload would fall into the text-edit section by that; therefore explicit emptiness check + safe backspace/count/start-row handling in setup.py.)

## 6. Phase 8 – Berry gathering + fishing (completed, incl. the formerly optional fishing)
- [x] P8.1 Status analysis: `gather` already exists as an action (+4 satiety/tick on
      grass/forest, fallback targets forest tiles in radius ~8); the basic function fulfils
      the "food without hunting" requirement from INSTRUCTIONS.md.
- [x] P8.2 (Recommended) Explicit berry patches: procedurally deterministic on
      forest/grass tiles, amount per tile + regrowth after N ticks; config section
      `worlds.gather.*` (historically at implementation time max_menge=5, yield
      +9 satiety per gather, regrow_ticks ≈ 14 days); without berries a smaller flat
      bonus (+2 instead of +4). The values were later adjusted in test/balancing runs;
      current state in config.yaml: berry_count=14, max_amount=6, gather_yield_hunger=8.0,
      regrow_ticks=48 (= 2 sim-days), flat_gather_bonus=2.0.
- [x] P8.3 Fallback prefers berry patches; renderer draws berry points on the
      tiles; HUD world bar shows "Berries: N"; save/load roundtrip + unit tests
      (harvest, regrowth, determinism).
- [x] P8.4 Headless re-validation 600 ticks after balancing (the gathering factor is a
      stability prop against starving); 3000-tick stability already proven in Phase 7.
- [x] P8.5 Fishing at the water as a second food source – implemented in the meantime
      (commit 96dca5b, "fishing as a new food source"): fish type in the animal rules system
      (`animals/`, aquatic, drifts in the lake), action `fish` in `_step_agent` with
      cooldown/success chance via config section `agents.fishing.*`, HUD line "Fish: N",
      fallback selection and a dedicated FishingTests suite (spawn only in water, drift/flee,
      hunger recovery, cooldown). This fully covers the INSTRUCTIONS.md example
      "berries or fish".

**Status Phase 8:** Completed – incl. the formerly optional fishing (P8.5).

## 7. Phase 9 – Manual tribe creation in the menu (requested by the user)
- [x] P9.1 Requirement intake: count + per agent name/gender/**age**/prompt manually,
      with pre-filled suggestions; affects both creation paths
      ("new world" and explicit "overwrite"), not load. Finally confirmed by the user
      (09.10.2026): age is also entered manually, setup applies to both creation
      paths, the 100-character prompt hard cap remains in force.
- [x] P9.2 New module `application/gui/setup.py` (class WorldSetup) + GUI state
      "setup" in `gui/app.py` between menu and sim.
- [x] P9.3 Suggestions ("pre-registered"): per index i alternating gender M/F,
      name/trait via LLM (`make_character`) if the endpoint is online, otherwise
      deterministically via slot seed (fallback `pick_character`); age is suggested as 16–34
      and is freely editable like all fields; prompt pre-fill via
      `make_initial_prompt(name, age, gender, trait, cap)` – name/gender/
      age/prompt are four independently hand-editable fields (no auto-sync).
- [x] P9.4 Input UX: rows with columns Name | Gender | Age | Prompt (+ count row
      and start row); row navigation (arrows/TAB/mouse click activates field), text input
      via KEYDOWN unicode + backspace, M/F toggle in the gender field, digit input
      for age; +- for count (1..max_agents_per_world; edited fields are kept when
      enlarging, new rows get fresh suggestions); hard limits on
      confirmation: name ≤ 8 chars, prompt ≤ init_max_chars via clip(), age clamped to
      [agents.age.child_until_years .. agents.age.death_age_limit] (5..70 from config.yaml),
      display "n/max" per field in the hint line; ENTER on start row = confirm,
      ESC = back to menu.
- [x] P9.5 `Simulation.new_world(..., roster=None)` + `_spawn_from_roster(roster)`:
      exactly the entered agents (name/gender/prompt/age), cave spots and
      story/cooldown staggering as before; age is transferred directly from the roster spec into
      `age_ticks` (per_year conversion) instead of `rng.uniform(16, 34)` – the clamping
      to [5..70] happens in the setup before the spawn, the sim rules remain untouched;
      the legacy auto path remains unchanged (headless & backward compatibility).
- [x] P9.6 Unit tests: roster spawn respects count/names/genders/ages/prompts,
      age-limit clamping kicks in; existing suite unaffected.
- [x] P9.7 Docs: STRUCTURE.md (setup.py entry), plan status, headless sanity run
      over the new roster path to check for no regression.

**Status Phase 9:** Implemented & verified (11.10.2026) – see progress log.

## 8. Phase 10 – INSTRUCTIONS reconciliation: conversations & runtime prompt edit (11.10.2026)
Systematic reconciliation of `INSTRUCTIONS.md` with the implementation; all remaining points
(NixOS/flake + install.sh, central config incl. LLM endpoint and configurable tick rate,
cave start, 3 save slots, max. 10 agents, procedural animals/weather without AI, reproduction
man+woman at < 10 members with parameterizable thresholds, food without hunting via berries,
attributes + persistent profile, init prompt ≤ 100 chars incl. manually creatable roster with
suggestions (Phase 9), sim-side prompt adaptation, menu/agent status/world info/top-down)
are already fulfilled. Two real gaps were closed:
- [x] P10.1 Gap analysis INSTRUCTIONS.md vs. code; missing points identified: inter-agent
      conversations with speech bubbles (§3 "Conversations") and user-side prompt adaptation at
      runtime (second half of §3 "Runtime adaptation"). Fishing was deliberately left
      optional at that time (P8.5), because the requirement example "e.g. gathering berries or
      fish" is already fulfilled by berries – it was implemented later in commit
      `96dca5b` (12.10.2026), see Phase 8.
- [x] P10.2 `simulation/conversations.py`: max. one agent pair per tick within configurable
      Manhattan distance, probability/cooldown/bubble duration via new config section
      `agents.conversation.*` (config.yaml + defaults); deterministic dialog pools over the seeded
      world-rng (reproducible per seed), optionally LLM-generated lines (`use_llm`, new method
      `LLMClient.conversation_line` with strict-JSON contract and graceful fallback); bubble state is
      transient on the agent and deliberately not serialized.
- [x] P10.3 Renderer: speech bubbles over speaking agents (transparency surface, line wrap,
      visibility window `bubble_ticks`), `draw_world(..., font=None)` backward compatible.
- [x] P10.4 GUI: `gui/prompt_editor.py` (class PromptEditor) via key E in the sim state; the simulation
      pauses during editing; live write access to `agent.prompt` with clip() hard cap per
      keystroke (never longer than init_max_chars); ESC/ENTER closes, changes are immediately part of
      the world state and travel with autosaves.
- [x] P10.5 Verification: new unit tests (conversation determinism + cooldown; editor cap &
      live editing) run green; GUI smoke over the complete path incl. editor pause (menu → setup → sim
      → E → ESC → QUIT). Headless A/B run (conversation on/off): identical survival behavior of the
      population → the Phase-10 changes do not alter the survival balance. Stated separately:
      with the deterministic seed "headless"/slot 0 the tribe dies out through animal attacks already
      around tick ~1250 (pre-existing balancing property, no Phase-10 effect) – documented as an open
      point because INSTRUCTIONS.md demands no survival goal. STRUCTURE.md + plan updated.

## 9. Phase 11 – LLM pacing & debug output (12.10.2026)
Goal: avoid request pile-up at the LM-Studio endpoint and debug raw LLM answers in the terminal.
- [x] P11.1 `llm.decisions_per_tick` (default 1, config editor range 1–32): max N
      LLM network calls per tick; postponed agents keep their last plan and decide in
      the next tick (no queue of requests at the endpoint).
- [x] P11.2 Timeout default 8 s → 30 s (`config.yaml` + defaults); `LLMClient._last_raw_text` holds
      the raw model answer (re-initialized before every attempt – no stale leak between agents).
- [x] P11.3 CLI flag `--debug-llm` (GUI and headless): prints `[LLM-Debug] <name>: <raw answer> -> <action>`
      per due agent to stdout; flag is passed through to simulation/GUI (`gui/app.py run(cfg, llm_debug)`).
- [x] P11.4 Tests: new `LLMPacingDebugTests` (budget limits calls/tick, config override kicks in live,
      debug flag prints the raw answer per agent via stdout capture); suite 32 → 35 tests, all green.
- [x] P11.5 LIVE VERIFICATION SUCCEEDED (12.10.2026) via `nix run .#application -- --headless 4 --debug-llm`
      (the Nix derivation runs in its own namespace, resolvable there; direct shell/Python access
      to the workspace is disrupted by the FS overlay: name lookups on older inodes → ENOENT).
      Output confirmed: [LLM-Debug] lines per due agent in the format "[LLM-Debug] <name>: <raw> -> <action>",
      tick budget kicks in live (Kaya tick 1, Grog postponed to a later tick), "(no reply from LLM)" when
      LM-Studio is not running. Afterwards: commit after user confirmation + tmp/ cleanup.

## 10. Phase 12 – Pause menu (ESC) during the simulation (12.10.2026)
Goal: ESC opens a pause menu in the running sim; ticking is paused. From the menu:
save the world and return to the main menu, or edit prompts (old key-E path removed).
- [x] P12.1 New module `gui/pause_menu.py` (`PauseMenu`, key conventions like `menu.py`):
      Resume / Save world & main menu / Edit the cavemen's prompts; ESC=resume, ENTER/SPACE/mouse=confirm.
- [x] P12.2 `gui/app.py`: Escape routing replaces "ESC quits the app"; prompt editor only reachable from
      the pause menu (key E removed); ticking paused for both editor AND pause menu; save &
      main menu saves explicitly (SaveError-friendly) and returns incl. slot list refresh.
- [x] P12.3 `gui/prompt_editor.py`: docstring/title adapted to the new entry point ("key E" removed).
- [x] P12.4 Tests: new PauseMenuTests (navigation/wrap, ENTER/SPACE/mouse, ESC=resume); suite 35→38.
      README key table/counter and STRUCTURE.md (tree + flow) updated.
- [x] P12.5 Verification: unit suite green (38 tests, 0.85 s, exit 0). IMPORTANT FINDING:
      `tests/test_core.py` line 585 contained the typo `from cavmen.gui.pause_menu`
      (one 'e' missing – the rest of the aborted last job); because of that the suite was red on
      import at every start. Fix: correctly to `application.gui...` (at that time still before the
      package rename Cavemen → application, commit 488d7aa). Since the shell namespace
      name lookups on old inodes still yield ENOENT, the run went over a fresh
      byte-identical copy in `./tmp/run` with a newly created `./tmp/venv` (Nix Python 3.14.7 +
      pygame-ce 2.5.8 via store pip). Committed as `ad2c766` (12.10.2026); the subsequent
      tmp/ cleanup is closed with P7.4.

## 11. Phase 13 – Conversations: info exchange about food sources (requested on 12.10.2026, completed)
Source: user supplement in INSTRUCTIONS.md §3 ("Conversations"): "They shall inform each
other about where food sources are." (The typo 'ifnromieren' was fixed in the P12 commit.)
Goal: speech bubbles contain real location info about the existing berry bushes instead of only
general phrases; deterministic and offline-safe like the rest of the conversation logic.
Status analysis (state 12.10.2026): `simulation/conversations.py` knows three pools (_GENERIC_, _HUNGRY_ with
the vague "berries around here!", _WEATHER_), lines are drawn over a per-tick seeded RNG (`{seed}-chat-{tick}`);
LLM option via `LLMClient.conversation_line(speaker, listener)` (strict JSON). The world holds the
bushes in `world.berry_tiles: {(x, y): amount > 0}` (~14 bushes from `worlds.gather.berry_count`); fishing/P8.5
is a second potential food source for future lines (implemented in the meantime via commit
`96dca5b`, see Phase 8 – the current food hint lines only mention berries, fish hints open).
- [x] P13.1 Design settled: direction (compass word) + distance in tiles; nearest bush =
      max amount, on a tie smallest Manhattan distance to both agents, then lexicographic
      tile order (`_nearest_food_source`, deterministic per seed); trigger: speaker or listener with
      hunger > `food_hint_hunger_below` (default 55) and chance `food_hint_chance` (0.35); no bush in radius
      → fallback to existing pools; radius `food_radius_tiles` = 24 (<=0 disables).
- [x] P13.2 Implementation in `conversations.py`: `_nearest_food_source()` + `_direction_from()` (compass word) +
      `_food_hint_line()`, as the preferred selection over the existing line pools; config keys in `config.yaml`
      and default in `application/config.py`; deterministic line, LLM-independent.
- [x] P13.3 Optional LLM path: `LLMClient.conversation_line(..., bush_context)` – when `use_llm=true` the
      bush context (relative position) is passed as an additional prompt line; the strict-JSON contract and
      the fallback to the deterministic hint line remain unchanged.
- [x] P13.4 Tests: unit tests for `_direction_from`, `_nearest_food_source` (determinism per seed, radius
      compliance, tie-breaks), hint lines (format/hunger threshold) + A/B verification: conversation ON
      vs OFF over 600 ticks → identical world states at all sample points (seeds 0–8, incl. seeds with
      a surviving tribe; speech bubbles are pure display).
- [x] P13.5 Docs (STRUCTURE.md + plan); commit after user confirmation: `7ba5e4a`
      – "Phase 13 – conversations share food source info";
      the related weather regression fix was pulled separately in commit `c70cbeb` (14.10.2026).

**Status Phase 13:** Completed on 12.10.2026, unit tests green, A/B run confirms no effect on
rules/world state; committed as `7ba5e4a` (commit date per git history 14.10.2026). **Additional finding during verification (outside the P13 scope):** `_pick_weather` in
`rules.py` was missing the `break` statement after the weighted roll since commit `96dca5b` – thereby every
weather roll landed on the last config state ("storm") and the weather stood permanently, which led to early starving of
the tribe in headless runs. Fixed by restoring the `break` (original behavior of commit
`0526b8a`, identical to the reference implementation `Weather.step`) + a new regression test
`test_weather_state_machine_cycles_across_states` in `tests/test_core.py`.

## 12. Phase 14 – World info panel left of the canvas (requested on 12.10.2026, completed on 14.10.2026)
Requirement: "The display of the world information shall be placed to the left of the canvas in which the
world is displayed, to increase readability." Status analysis: currently `gui/hud.py::draw_top_bar`
(a single line above/through the canvas: day/weather/tribe/animals/fish/berries) and `draw_panel`
(the agent panel) draw into the image area; window geometry comes from `gui/app.py`.
- [x] P14.1 Layout design: fixed left column (e.g. 260–300 px) outside the world render for the
      world info, line-by-line instead of a single compact line (better readability); canvas offset in
      `renderer.py`/`app.py` shifted accordingly and window width adapted; the agent panel stays
      right-bottom in the viewport, unless you want it on the left too – decision at P14.1.
- [x] P14.2 Implementation: `gui/hud.py` (new/separated `draw_side_panel` + migration of the top bar content),
      geometry in `gui/app.py`, renderer coordinate offset; camera follow and bubble sprites remain
      unchanged relative to the world viewport.
- [x] P14.3 Verification: unit/smoke test for the layout facts (column widths, no overlap with
      the canvas), GUI smoke over the dummy video driver (menu → setup → sim → ESC pause → QUIT); suite
      green; docs (README keys/view + STRUCTURE.md) updated.
- [x] P14.4 Commit after user confirmation: `6b7345e` (14.10.2026) – "Phase 14: fixed left sidebar for world info + canvas offset (offset_x)".

**Status Phase 14:** Completed on 14.10.2026. hud.py rewritten: draw_top_bar/draw_panel replaced by the fixed left sidebar (draw_side_panel: world info line-by-line + agent panel), geometry clamping via side_panel_width() (MIN_PANEL_W=120, canvas ≥80 px); renderer.draw_world(..., offset_x) shifts the entire world viewport to the right; width from gui.side_panel_w in config.yaml and application/config.py (at that time still cavmen/, default 300 px). Verification: 3 new layout unit tests (SidePanelLayoutTests), suite 48/48 green, plus headless GUI smoke (SDL_VIDEODRIVER=dummy, one full frame with a real simulation). Additional finding: typo cavmen in the log strings of llm/client.py and in a test comment fixed.


## 13. Phase 15 – GUI bug fixes & UX improvements (requested on 14.10.2026)
Requirement: fix four user-visible defects/UX weaknesses in the existing screens;
simulation, world state and save format remain unchanged.
Status analysis (verified in the code):
- `gui/hud.py::_draw_agent_entries`: all three vitals lines (HP/STA/HUNGER) are drawn on
  the same y coordinate – the last-drawn hunger bar including its label
  thereby covers the HP/stamina bars; the bar start (x+46) additionally collides with
  the wider "HUNGER" label text. → Entries were made unreadable by the overlap.
- The side panel additionally showed the prompt of the selected caveman (the "Prompt:" section); that is
  redundant, because the prompt is controllable via pause menu → modal runtime prompt editor.
- `gui/setup.py`: no handling for when the row list (count + 10 agents + start row)
  no longer fits into the window height – lower rows run out of the visible area (no scroll).
- `gui/prompt_editor.py`: all names with their full prompts on one screen without
  individual selection; long prompts exceed the window height without scroll option.

- [x] P15.1 Overlap fix side panel (`hud.py`): every HP/STA/HUNGER line gets its own
      vertical step, the status bar starts behind the widest label text and is
      centered per line; drawing clamped at the bottom sidebar edge → no entry covers
      any other one anymore (pure geometry `vitals_bar_geometry()` unit-testable).
- [x] P15.2 Remove the prompt display from the side panel (control runs via the pause menu);
      "Life story" remains; docstring of `hud.py` + STRUCTURE.md updated.
- [x] P15.3 List overflow in the new-world dialog (`setup.py`): vertical scrolling of
      the row list via mouse wheel, auto-scroll to the active field on arrow/TAB navigation,
      mouse hit test with scroll offset; hint line extended with "wheel=scroll".
- [x] P15.4 Two-stage prompt editor (`prompt_editor.py`): stage 1 = pure name list
      (arrow keys/mouse); click or ENTER on a name opens stage 2: large input field
      for exactly this agent with the full, line-wrapped prompt; if the
      content doesn't fit the window height, vertical scrolling (mouse wheel/PAGEUP-PAGEDOWN/up-down);
      live write access with clip() hard cap is preserved; ESC hierarchy: editor → back to the
      name list, list → close completely.
- [x] P15.5 Verification: new unit tests (vitals bar geometry without overlap, setup scroll
      clamping/auto-scroll/hit test with offset, two-stage flow incl. "typing only in the editor",
      wheel clamp); complete suite green; README + STRUCTURE.md updated.
- [x] P15.6 Commit after user confirmation: `d0ad486` (14.10.2026) – "Phase 15: GUI fixes – sidebar vitals without overlap, setup scroll, two-stage prompt editor; pygame version-safety (.move(), unicode-defensive), isprintable('') fix; docs + tests updated (56/56 green)".

**Status Phase 15:** Completed on 14.10.2026 – P15.1–P15.5 implemented and verified (suite 56/56 green; details in the progress log); committed as `d0ad486`.



## 16. Phase 16 – Seeding at world creation (requested on 15.10.2026)
Requirement (INSTRUCTIONS.md §2 "Seeding"): when creating a world, a seed shall be enterable, in order to make generation consistent/reproducible – easier to test than a new random world every time.
Status analysis: world generation was already seed-based (`World(cfg, seed=...)`, deterministic; missing seed ⇒ fresh random seed), but the user could not enter the seed anywhere – GUI setup and CLI always created new random worlds.
- [x] P16.1 `gui/setup.py`: new editable **seed row** (row index 1) between count row and agent rows; deterministically pre-filled per screen with a fresh random value (`random.randrange(1 << 30)`), so quick start via ENTER is immediately reproducible; digit input with backspace and a hard cap of max. 10 places (fits safely in `< 2**30`); empty/invalid ⇒ `None` = fresh random seed as before; `_confirm()` additionally yields `"seed"` (int|None).
- [x] P16.2 `gui/app.py`: `_start_simulation(..., seed=...)` accepts the seed and forwards it to `Simulation.new_world` (new & overwritten worlds); the load path remains unchanged. All existing callsites in app.py updated with keyword arguments.
- [x] P16.3 CLI: new argument **`--seed N`** (`__main__.py`, `int`) for reproducible world generation in headless/GUI mode – deterministic reproduction also without GUI.
- [x] P16.4 Observability: the seed is displayed in the main menu on load items ("Load World 3 – <name> · Day X – Seed N"); additionally `save_load.list_slots()` delivers the stored `"seed"` from the save (already serialized via `World.to_dict`, no new save format).
- [x] P16.5 Verification: 5 new unit tests (`Phase16SeedingTests`: seed row + TAB order, digit cap/backspace, confirm parsing with fallback to None, identical simulation for the same seed for tiles/berries/tribe/animals incl. counter-check with another seed, menu display of the stored seeds); existing Phase-15 layout/navigation tests adapted to the new row arrangement (start row now `count + 2`). Suite **61/61 green** via `nix run .#default -- -m unittest discover -s tests` (Python 3.12.7, pygame 2.6.0). Live check: two headless runs with the same seed byte-identical, a run without seed deviates. Docs README.md + STRUCTURE.md updated (feature list, CLI table `--seed N`, test counter, setup/headless descriptions).

**Status Phase 16:** Completed on 15.10.2026 – P16.1–P16.5 implemented and verified (suite 61/61 green, live reproducibility demonstrated); awaiting user confirmation for the commit.

## 17. Phase 17 – Food storage & inventory per caveman (INSTRUCTIONS.md §2 "Storage", requested on 15.10.2026)
Requirement: *Cavemen store leftover food in the cave; every food source generates an additional amount of food according to how dangerous it is to collect; limited inventory per caveman; deposit into the cave's infinite shared storage for everyone to consume; cavemen can also eat from their inventory and give food to others directly.*

Status analysis: Currently every food action is immediately converted into satiety (`hunger_bonus` in `_step_agent`) – there is neither a storable amount, nor a personal inventory, nor a shared cave storage. Action vocabulary `{move, hunt, gather, fish, rest}` (LLM grammar `llm/client.py`, deterministic fallback rules `llm/fallback.py`). HUD shows only vitals; save format v1 has no storage keys → legacy compatibility needed.

### 17a. Design (recommended – utilization model confirmed by the user on 15.10.2026)
**Unit model:** atomic integer "food units". Gathered food goes **first into the personal inventory**; satiety is created **only by the explicit `eat` action** (full inventory model, user decision 1/3). Every successful food action thereby generates `units_by_source` units – scaled by collection danger: berry=1 (low), flat gathering=1 (low), fishing=2 (medium), hunting=3 (high). The previous **immediate satiety (`hunger_bonus`) is thereby replaced**, not supplemented → net less satiety per tick; counter-steering via the config knobs `units_by_source` / `eat_restore_per_unit` (see P17.7 balance check), no code changes needed.

**Configuration** – new block `agents.storage` in config.yaml + mirrored defaults in config.py (English comments, Danger→Units explanation):
```yaml
agents:
  storage:                        # leftover-food storage & per-caveman inventory
    inventory_cap_units: 12       # max storable units carried by one caveman
    eat_restore_per_unit: 8.0     # satiety restored by eating one stored unit
    give_radius_tiles: 4          # direct giving within this Manhattan distance
    deposit_inside_cave: true     # depositing only works while standing in the cave
    units_by_source:              # storable units per successful action, scaled by danger
      berry: 1                    # low collection danger
      flat_gather: 1              # low collection danger
      fish: 2                     # medium collection danger
      hunt: 3                     # high collection danger (any wounded/killed prey)
```

**New actions** (in `ACTIONS` of llm/client.py + verb handling in `_step_agent`):
- `eat`: 1 unit from the personal inventory ⇒ hunger += eat_restore_per_unit. With an empty inventory AND the caveman on a cave tile: 1 unit from the shared `world.cave_storage` (shared, "for everyone"). Outside the cave with empty hands: no-op.
- `deposit`: only on cave tiles: entire personal inventory → `world.cave_storage`; throttled story entry ("stored N food in the cave").
- `give`: 1 unit to the **nearest** living caveman within give_radius (tie ⇒ hungriest; the recipient must have inventory space); no eligible recipient ⇒ no-op; short story entries for both.

**Further rules:**
- Overflow beyond the inventory cap: automatically deposited only in the cave, otherwise lost (deterministic, documented).
- Death: the inventory of a deceased caveman is lost (no inheritance into the cave – deliberately simple).
- Serialization: `inventory_units` (agent) + `cave_storage` (world); save version 1 → 2; legacy saves ⇒ default 0 via `.get()`, no migration script needed.

### 17b. Subtasks
- [ ] P17.0 Finalize the open design decisions with the user (see 17c)
- [ ] P17.1 State & config: `agents/agent.py` (`inventory_units` incl. to_dict/from_dict), `world/generation.py` (`cave_storage`, version bump, legacy default), config.yaml + defaults in config.py (`agents.storage`)
- [ ] P17.2 Rule engine `simulation/rules.py`: unit generation per source on successful gather/hunt/fish in `_step_agent`; **the previous immediate satiety (`hunger_bonus`) is removed** (replaced by the inventory model), movement/stamina costs remain unchanged; verb handling `eat`/`deposit`/`give` incl. radius/cave checks, cap and throttled story entries; new deltas in STAMINA_DELTA/HUNGER_DELTA (eat = satiety gain, no stamina cost)
- [ ] P17.3 `llm/fallback.py`: deterministic priorities (offline mode must survive the new food too) – in cave + full inventory ⇒ deposit; hunger < 100 and (inv > 0 or (in cave & store > 0)) ⇒ eat; very hungry neighbor in radius (hunger < 25) + own inv ≥ cap/2 ⇒ give; otherwise resupply: the existing search logic for berries/fishing/hunting is reused, but the trigger changes from the hunger threshold to the inventory fill level (resupply while inv < cap), priority berries → fishing → hunting as previously documented; adapt the affected fallback tests
- [ ] P17.4 `llm/client.py`: extend ACTIONS by `eat`/`deposit`/`give`, SYSTEM_PROMPT describes the storage/inventory rules, the decide_action context line gets "Inventory X/cap, cave store Z, inside cave: yes/no"; optional `prompts.adapt_prompt` extra "Cave store N" only for cavemen in the cave (mind the 100-char cap)
- [ ] P17.5 `gui/hud.py`: the world info block gets a new line "Cave food: N"; agent lines get "(food n)" appended to the name line – **no geometry change**, the Phase-15 layout remains stable, string tests only
- [ ] P17.6 Headless observability `simulation/game_loop.py`: extend the periodic snapshot lines by cave storage + total inventory; CLI/`--debug-llm` unchanged
- [ ] P17.7 Tests & verification: new unit tests (yields per danger level, cap/overflow with and without cave, deposit cave gate, eat from inventory vs. shared store outside the cave, give target selection/cap/no-op incl. story entries, save roundtrip v2 incl. legacy default); complete suite green via `nix run .#default -- -m unittest discover -s tests`; headless A/B runs (same seed): determinism & crash-freedom **plus** balance comparison old vs. new food logic (hunger/death statistics; if noticeably more starving, readjust `units_by_source`/`eat_restore_per_unit` – config only, no code); GUI smoke frame (SDL_VIDEODRIVER=dummy)
- [ ] P17.8 Docs: STRUCTURE.md (agents/rules/config/serialization + Phase-17 line), README.md feature list, status in this plan updated; commit only after user confirmation

### 17c. Design decisions (point 1 decided; points 2–3 open with the defaults named above)
1. **Utilization model – decided on 15.10.2026: full inventory model** (food goes first into the personal inventory, satiety only through explicit `eat`; the previous immediate satiety is replaced; details design section 17a).
2. **Yield per species** (e.g. wolf 2 / bear 4 / mammoth 6) instead of the generic `hunt: 3`? Default: generic; optionally as a table in config.yaml.
3. **Fallback `give`:** thresholds as above (neighbor hunger < 25, own inventory ≥ cap/2)?

Optional extensions (deliberately NOT in this phase): conversation hints about the cave storage, storage display in the pause menu, per-species yield table.
