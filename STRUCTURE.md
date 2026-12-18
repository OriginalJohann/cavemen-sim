# Cavemen – Project Structure

Ice-age tribe AI simulation: tick-based deterministic survival simulation with
LLM-driven agents (OpenAI-compatible API), procedural world, and Pygame GUI in
top-down pixel-art style. Runs fully without an LLM via the fallback.

## Architecture Principle
The deterministic simulation logic is strictly separated from the asynchronous
LLM communication: `simulation/` only knows the interface "the LLM delivers a
validated Action or None". Every error situation (timeout, invalid answer,
offline) falls back to `llm/fallback.py` — the simulation never crashes and
never blocks (the LLMClient carries an offline latch after the first complete
timeout).

## Directory Overview
```
cavemen/
├── AGENTS.md              # Agent workflow rules (read before any task)
├── INSTRUCTIONS.md        # Product requirements (user-authored)
├── STRUCTURE.md           # This file
├── README.md              # Project overview + setup
├── HANDBOOK.html          # User Handbook (starting, controls, tests)
├── config.yaml            # Runtime config; every key has a default in application/config.py
├── flake.nix              # Nix flake: Python+SDL environment (dev/test)
├── shell.nix              # Nix dev shell (non-flake fallback)
├── install.sh             # checks → sets up → starts (robust, non-interactive)
├── plans/                 # Plan files, one per task (snake_case + timestamp, AGENTS rule)
├── tests/                 # Test suite: python -m unittest discover -s tests
│   ├── __init__.py
│   └── test_core.py       # all tests (scope see "Tests & Development" section)
└── application/
    ├── __init__.py        # Package marker
    ├── __main__.py        # Entry point: CLI (GUI default, --headless N, --no-llm, --debug-llm, --seed)
    ├── config.py          # Config class: config.yaml + defaults; update_config_values()
    │                      # (details see "Configuration" section)
    ├── simulation/
    │   ├── game_loop.py   # Simulation: world creation, tribe init (LLM characters),
    │                      # tick() run, headless runner, snapshots
    │   ├── rules.py       # Deterministic tick rules: vitals, movement, hunt/hit,
    │                      # weather, aging, death/reproduction, animal stocking, fishing,
    │                      # LLM pacing (decisions_per_tick) – details see "Configuration" section
    │   └── conversations.py  # Agent conversation (speech bubbles): deterministic dialog pools
                              # via seeded world-rng, optional LLM lines, food hints –
                              # details see "Configuration" section
    ├── world/
    │   ├── generation.py  # Procedural world (seed): tiles, cave, forest/water/hills
    │   │                  # + world serialization (to_dict/from_dict)
    │   └── save_load.py   # JSON saves in ~/cavemen_welten/ (config: worlds.save_dir),
    │                      # max. 3 slots, overwrite only with force=True
    ├── agents/
    │   ├── agent.py       # Agent data object: vitals, age, story log, age_years(),
    │   │                  # prompt queue
    │   └── prompts.py     # Init prompt (hard < 100 chars) + runtime-adaptive prompts
    │                      # (also length-limited)
    ├── animals/
    │   ├── animals.py     # Procedural animals/dinosaurs (mammoth, cave bear, wolf, triceratops,
    │   │                  # fish): migration/flee/enemy attacks; fish drift in the lake
    │   └── weather.py     # Weather and day cycle with effect factors
    ├── llm/
    │   ├── client.py      # OpenAI-compatible /chat/completions client (urllib),
    │   │                  # timeout/retry, JSON validation of actions, offline latch,
    │   │                  # _last_raw_text for [LLM-Debug] output
    │   └── fallback.py    # Deterministic agent decision without LLM: rest when
                            # exhausted+sated, hunt in radius, fish at the lakeshore,
                            # otherwise path to food/safety source
    └── gui/
        ├── app.py         # App loop: states Menu → Setup (new/overwritten world only)
        │                  # → Sim; tick pacing, autosave every N ticks + F5 manual save
        ├── setup.py       # Manual tribe creation (WorldSetup): 4-column form
        │                  # name/gender/age/prompt + seed, count, and start row;
        │                  # seed row editable (digits, max. 10 places, empty = fresh
        │                  # random seed) for reproducible world generation; _confirm() yields
        │                  # seed (int|None); mouse-wheel scroll + auto-scroll of the active field
        ├── prompt_editor.py  # Modal runtime prompt editor (via the pause menu): pauses
                          # the sim; two-stage – stage 1 scrollable name list (arrows/mouse),
                          # ENTER/click opens stage 2: large input field for exactly one
                          # agent with vertical scroll (mouse wheel/PAGEUP-PAGEDOWN/arrows,
                          # clamped); live write access to agent.prompt with clip() hard cap;
                          # ESC hierarchy: editor -> name list, list -> close completely
        ├── pause_menu.py  # ESC pause menu during simulation (key ESC; sim paused):
                          # Resume / Save world & main menu / open modal prompt editor
        ├── config_editor.py  # Modal global settings menu (main menu → "Edit settings"):
                          # 15 editable values (incl. llm.decisions_per_tick) with type/range/
                          # URL validation, ENTER=save in place via update_config_values(),
                          # ESC=abort
        ├── menu.py        # World selection menu (new/load/overwrite; ENTER=confirm)
        ├── renderer.py    # Top-down pixel-art rendering: tiles incl. berry points, animals,
        │                  # agents, speech bubbles over speaking agents, camera follow;
        │                  # world viewport offset via offset_x (left sidebar)
        └── hud.py         # Fixed left sidebar (world info lines + agent list);
                          # own line per HP/STA/HUNGER bar (vitals_bar_geometry(),
                          # bar behind the widest label), rendering clamped at the
                          # bottom sidebar edge; prompt display removed (reached via
                          # pause menu -> prompt editor)
```

## Runtime Paths
1. **GUI**: `python -m application` → `gui/app.py run(cfg)`: menu (slots 1–3:
   new world / load / explicit overwrite; ENTER=start, ESC=quit); for
   new/overwritten worlds the setup screen (`gui/setup.py`:
   name/gender/age/prompt per agent + seed row pre-filled (empty = fresh random seed), ENTER starts the sim; Phase 15: row list scrolls via mouse wheel, auto-scroll of the active field on navigation)
   comes in between,
   then the sim loop with tick pacing, autosave every N ticks + F5 manual save; ESC opens a pause menu in the simulation
   (`gui/pause_menu.py`; sim paused): Resume / Save world & main menu / modal prompt editor (`gui/prompt_editor.py`) for live prompt editing;
   main menu → "Edit settings" opens the global settings menu (`gui/config_editor.py`),
   ENTER saves in place in config.yaml (comments are preserved), ESC aborts;
   renderer (camera follows the tribe) incl. speech bubbles over speaking agents
   (`simulation/conversations.py`) + fixed left sidebar for world info & agents (gui.side_panel_w, default 300 px); canvas is drawn shifted to the right.
2. **Headless**: `python -m application --headless TICKS [--no-llm] [--debug-llm] [--seed N]` → periodic
   snapshot lines on stdout (tests/demos, no GUI screen needed).
3. **LLM loop per tick**: for every due decision the sim calls the
   client; invalid/missing answer → fallback rule. Character creation
   at new start uses the same path (name/trait ≤ 8/12 chars).

## Configuration
`config.yaml` in the repo root (read by `application/config.py`, paths relative
to the process CWD). Core switches: `simulation.max_agents` (tribe size ≤ 10),
`animals.types.*.speed/aggro_chance/hunt_damage`, `llm.base_url/model/timeout_s (30 s)/
max_retries/max_tokens/decisions_per_tick (LLM network calls per tick)`, `worlds.gather.*` (berry patches: max_amount/yield/regrow_ticks),
`agents.conversation.*` (speech bubbles: distance/cooldown/bubble duration/use_llm, food hints: food_radius_tiles/food_hint_hunger_below/food_hint_chance), agents.fishing.* (fishing at the lakeshore: chance/yield/cooldown),
`worlds.save_dir/max_worlds`, `gui.sim.llm`. All
values have defaults in `config.py`; the yaml can override most of them.

## Tests & Development
- `tests/test_core.py` – unittest suite (world generation, save/load roundtrip,
  rules/stability headless, berry gathering (harvest/regrowth/determinism),
  roster spawn (Phase 9), conversations/speech bubbles + runtime prompt editor (Phase 10), pause menu (ESC, Phase 12),
  LLM client fallback, fishing suite (spawn/drift/fallback decision/hunger recovery/cooldown), Phase-15 GUI fixes (vitals bar geometry without overlap + sidebar edge clamping,
   setup scroll: wheel clamp/auto-scroll/mouse hit test with scroll offset, two-stage prompt editor incl. typing only in the
   editor stage and wheel/PAGEUP-PAGEDOWN clamp), Phase-16 seeding (setup seed field: digit cap/backspace, confirm parsing with fallback to None, identical simulation for the same seed incl. tribe/animals, menu display of the stored seed)). Invocation:
  `python -m unittest discover -s tests`.
- NixOS: `flake.nix` + `shell.nix` provide the Python+SDL environment;
  `install.sh` checks → sets up → starts (robust, non-interactive).

## Known Constraints / Decisions
- A Pygame wheel for newer Pythons may be missing; pygame-ce is drop-in compatible
  (verified with pygame-ce 2.5.8 in the tmp venv environment).
- Balancing: measured behavior (headless, deterministic seed "headless"/slot 0): the
  tribe shrinks significantly through animal attacks; without reproductive recovery (the birth cooldown
  of 6 months is too slow when only one gender survives) extinction can occur around tick ~1250. The earlier "3000-tick stability" no longer counts as a general
  guarantee; balancing (e.g. animal aggro/cooldowns/yields) is an open point, deliberately not resolved in Phase
  10 – INSTRUCTIONS.md demands no survival goal for the tribe.
