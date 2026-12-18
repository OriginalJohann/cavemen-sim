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

## Configuration & further docs

All thresholds (tribe size, berry/fish yield, animal aggro, LLM endpoint, weather weights …)
are centralized in **`config.yaml`** in the repo root; most of them have a default in `application/config.py`.
In-depth architecture docs: [`STRUCTURE.md`](STRUCTURE.md) · project rules: [`AGENTS.md`](AGENTS.md).

Starting, CLI options, GUI controls and test instructions moved to the User Handbook:
`HANDBOOK.html` in the repo root.

