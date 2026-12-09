---
type: note
updated: 2026-12-08
tags: [pygame, python]
---

# Cavemen – Ice-Age Tribe Simulation

Part of the **flosDevBox** hub repo: [github.com/OriginalJohann/flosDevBox](https://github.com/OriginalJohann/flosDevBox)

A tick-based, deterministic survival simulation of a cavemen tribe in the
Ice Age. The world is generated procedurally (lake, forest, hills, cave), and the agents
(with names, traits, age, and individual prompts) decide every hour
(logic tick) what they do: gather berries, hunt animals, fish at the shore, wander,
reproduce, or rest.

## What can the app do?

- **LLM-driven agents (optional):** Decisions run through any OpenAI-compatible
  `/chat/completions` endpoint (e.g. LM-Studio). If no endpoint is reachable, every decision falls back
  deterministically to `llm/fallback.py` – the simulation never crashes or blocks and runs completely offline.
- **Procedural world:** Seed-based tile world with cave, forests, lakes, berry bushes,
  and wildlife (mammoth, cave bear, wolf, triceratops) plus fish in the lake (drift + flee).
- **Survival mechanics:** Hunger/stamina/HP values, weather cycle (cold/mild/hot/rain/storm),
  aging, reproduction with birth cooldown, and death.
- **Interaction & story:** Agents converse via speech bubbles (deterministic or via LLM);
  the camera follows the tribe in a top-down pixel-art renderer (Pygame).
- **Persistent world slot system:** up to three worlds are automatically saved as JSON to
  `~/cavemen_welten/` (autosave + manual save via F5); the GUI starts with a menu
  (create new world / load / overwrite) and optionally a setup page
  on which the agent roster (name/gender/age/prompt) can be specified manually;
  when starting a new world, a **seed** can additionally be entered to make world
  generation reproducible (empty = fresh random seed).

## Requirements

- Python ≥ 3.10
- `pygame` **and** `pyyaml` (alternatively pygame-ce – drop-in compatible)
- NixOS: `flake.nix` / `shell.nix` provide the complete environment without manual installation

## Starting

### Quick start (recommended, also on NixOS)

```bash
./install.sh            # checks Python+deps, creates .venv/ if needed, and starts the GUI
```

The script forwards additional arguments directly to the app, e.g.:

```bash
./install.sh --headless 300     # no GUI: 300 ticks, JSON snapshots on stdout
```

### Manually (without Nix)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pygame pyyaml
python -m application            # run from the repo root; config.yaml is read from there
```

### NixOS

```bash
nix shell .                     # interactive environment shell
nix run .#cavemen               # start the simulation directly (GUI default)
nix run .#cavemen -- --headless 300   # pass CLI args to the app ("--" separator required!)
```

Run both commands from the **repo root** – `config.yaml` and the sim package are loaded from there.

## Command-line options (`python -m application`)

| Option | Meaning |
|---|---|
| `--config PATH` | Path to the config (default: `config.yaml` in the working directory) |
| `--headless TICKS` | Runs N ticks without GUI and exits; prints JSON reports per phase (ideal for tests/demos) |
| `--no-llm` | Disable the LLM endpoint completely (fallback logic only) |
| `--debug-llm` | Prints the raw LLM answer of every caveman per decision in the terminal (`[LLM-Debug] Name: answer -> action`) – useful for debugging prompts/timeouts |
| `--seed N` | World seed for reproducible world generation (headless mode; additionally enterable on the setup screen in the GUI) |

## Controls in the GUI

| Key | Function |
|---|---|
| ENTER | Selection in the world menu / confirm setup, start the simulation |
| ESC | Leave the menu respectively quit the app |
| ESC | Pause menu in the simulation (paused): Resume / save world & main menu / edit prompts (modal two-stage prompt editor: name list -> input field per agent, scrollable) |
| Main menu → "Edit settings" (ENTER = save) | Global settings menu: edit central `config.yaml` values in the GUI; ESC aborts. The in-place save preserves comments and line order. |
| F5 | Manual world save to the current slot |
| Mouse wheel / PAGEUP-PAGEDOWN | Vertical scrolling on the setup screen and in the modal prompt editor (name list & input field) |


## Configuration & further docs

All thresholds (tribe size, berry/fish yield, animal aggro, LLM endpoint, weather weights …)
are centralized in **`config.yaml`** in the repo root; most of them have a default in `application/config.py`.
In-depth architecture docs: [`STRUCTURE.md`](STRUCTURE.md) · project rules: [`AGENTS.md`](AGENTS.md).

## Tests

```bash
python -m unittest discover -s tests   # 63 tests: world, save/load, rules, berries, fishing, conversations/prompt editor, LLM client (/v1 fallback) incl. tick budget + --debug-llm, config editor & persistence, Phase-15 GUI fixes (sidebar vitals without overlap, setup scroll, two-stage prompt editor), pause menu, Phase-16 seeding (setup seed field, confirm parsing, reproducible simulation per seed, menu display)
```
