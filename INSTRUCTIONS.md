# Project Specification & Requirements: Cavemen AI Simulation (Linux / NixOS)

* **Role:** Experienced software architect and full-stack developer.
* **Target platform:** Linux, optimized for smooth executability on **NixOS** (including `flake.nix` / `shell.nix` for dependencies such as OpenGL/SDL/Python).
* **Distribution:** Single-script installation (robust Bash script) for automated checking, setup, and execution. The software's language shall be English.

---

## 1. Architecture & Core Technologies

* **Modular design:** Cleanly structured codebase (e.g. Python with Pygame, or Godot/Rust, depending on performance and installation requirements).
* **Configurability:** Central configuration file or UI parameters for all limits and thresholds (thresholds for agents, aging, reproduction, LLM endpoints).
* **LLM integration:** Configurable endpoint (supports local providers such as LM-Studio via an OpenAI-compatible API, as well as external providers).

## 2. Simulation Rules & Game World

* **Start & save state:** Each tribe starts in a freshly generated, bounded world directly inside a cave. Worlds must be saveable and loadable (max. 3 worlds at a time).
* **Scale:** Maximum of 10 cavemen (AI agents) per world at the same time.
* **Non-AI actors:** Animals (ice-age animals and dinosaurs) and the weather act according to fixed procedural rules/scripts without LLM control.
* **Reproduction:** If the tribe falls below 10 members, a man and a woman can jointly bear offspring (parameterizable age and condition thresholds).
* **Food without hunting:** There shall be ways to obtain food without hunting, e.g. gathering berries or fishing.
* **Tick rates:** The simulation's tick rate shall be configurable so that users with more powerful systems get a faster simulation.
* **Observability:** The application shall be startable via a command-line argument in a mode that displays the communication with the LLM endpoint in the terminal.
* **Seeding:** To make testing easier, it shall be possible to enter a seed when creating a world, in order to make generation consistent.
* **Storage:** Cavemen should get the ability to store leftover food inside their cave. Every food source should generate an additional amount of food according to how dangerous it is to collect. This food can be kept in a limited inventory per caveman and can be deposited into the cave's infinite shared storage for everyone to consume. Cavemen can also eat from their inventory and give food to others directly.

## 3. Agent Management & Attributes

* **Attributes:** Every caveman has hit points (HP), stamina, hunger, an age-dependent system, and a persistent profile for life stories.
* **Initialization:** Generation at world start via an individual prompt (max. 100 characters, incl. name, age, gender, personality traits).
* **Runtime adaptation:** Dynamic adjustment of the individual agent prompt during the running simulation. In addition to updating the prompts with world information by the simulation, it shall also be possible for the user to adjust the prompts at runtime.
* **Configurability:** When creating a new world, a dialog shall open in which the number of cavemen and their attributes can be determined. Name, gender, age, and prompt shall be enterable by the user. Pre-filling with randomized suggestions for a quick start is desired.
* **Conversations:** The agents should be able to communicate with each other. These conversations shall be displayed in speech bubbles. They shall inform each other about where food sources are.
* **World properties:** World properties, such as tick rate, LLM endpoint, or the cavemen count and reproduction parameters (list not final) shall be configurable in a separate menu, reachable from the start screen.

## 4. Graphical User Interface (GUI)

* **Visualization:** Real-time observation of the simulation in a top-down view.
* **Graphic style:** Pixel graphics (charming retro look).
* **UI & controls:** Main menu on start, display of agent status (hunger, HP, stamina, age, profile) and world information (weather, time of day, animals), pause menu while the simulation is paused — returns to the main menu and allows adjusting the cavemen's prompts.
