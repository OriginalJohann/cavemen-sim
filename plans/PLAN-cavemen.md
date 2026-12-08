---
type: plan
updated: 2026-10-15
---

# Umsetzungsplan: Höhlenmenschen-KI-Simulation

Statuslegende: [ ] offen | [/] in Arbeit | [x] fertig

## 1. Technologieentscheidung (bestätigt)
- Python 3 + pygame (SDL2) für GUI; urllib/httpx-kompatibel für LLM;
  OpenAI-kompatible API (lokal: LM-Studio, extern beliebig).
- Deterministische Simulation (Regeln), LLM nur für Agenten-Entscheidungen.
  LLM-Fallback: Simulation läuft ohne Endpunkt weiter (Offline-Latch im Client).
- NixOS via `flake.nix` / `shell.nix`; Single-Script-Installation `install.sh`.

## 2. Zielstruktur
```
application/      Python-Paket, ehemals "cavemen/" (Umbenennung Commit 488d7aa;
                  die App behält den Namen Cavemen) – Details siehe STRUCTURE.md
├── __main__.py     Einstieg + CLI (--headless N --no-llm)
├── config.py       zentrale Konfiguration (config.yaml + Defaults)
├── simulation/     game_loop.py, rules.py
├── world/          generation.py, save_load.py  (max. 3 Slots)
├── agents/         agent.py, prompts.py        (Prompt <= 100 Zeichen)
├── animals/        tier/saurier prozedural + Wetter
├── llm/            client.py, fallback.py
└── gui/            menu.py, renderer.py, hud.py
flake.nix / shell.nix / install.sh / config.yaml / STRUCTURE.md
```

## 3. Phasen & Aufgaben (alle fertig – siehe Fortschrittsprotokoll)
### Phase 0 – Fundament
- [x] P0.1 Plan-Dokument anlegen (dieses File)
- [x] P0.2 flake.nix + shell.nix
- [x] P0.3 install.sh (prüfen -> einrichten -> starten, robust)
- [x] P0.4 Projektgerüst + config.yaml
- [x] P0.5 STRUCTURE.md
### Phase 1 – Konfiguration & LLM
- [x] P1.1 config.py (Schwellwerte; Defaults spiegeln config.yaml)
- [x] P1.2 llm/client.py (OpenAI-kompatibel, Timeout/Retry + Offline-Latch)
- [x] P1.3 llm/fallback.py (deterministisches Verhalten ohne LLM)
### Phase 2 – Welt & Speicher
- [x] P2.1 world/generation.py (prozedural, Seed, Höhle, Vegetation, Wasser)
- [x] P2.2 world/save_load.py (JSON, 3 Slots, Überschreib-Schutz via force-Flag)
### Phase 3 – Agenten
- [x] P3.1 agent.py (HP/Stamina/Hunger/Alter, Lebensgeschichte-Profil)
- [x] P3.2 prompts.py (Init-Prompt <=100 Zeichen, Laufzeit-Anpassung)
- [x] P3.3 pro-Tick LLM-Entscheidungen + Validierung/Fallback
### Phase 4 – Nicht-KI-Akteure & Umwelt
- [x] P4.1 animals/ (Mammut, Höhlenbär, Wolf, Triceratops; Regeln nur)
- [x] P4.2 weather.py (Wetterzyklus + Tageszeit, Effekte)
### Phase 5 – Reproduktion & Stammregeln
- [x] P5.1 rules.py (Nachwuchs wenn <10 im Altersfenster, Tod)
### Phase 6 – GUI
- [x] P6.1 renderer.py (Top-Down, Pixelart ~16px, Kamera-Follow auf den Stamm)
- [x] P6.2 menu.py (Neue Welt / Laden / explizites Überschreiben / Beenden; ENTER=Bestätigen)
- [x] P6.3 hud.py (Agent-Panel + Welt-Leiste)
### Phase 7 – Integration & Tests
- [x] P7.1 Unit-/Smoke-Tests headless (tests/test_core.py, unittest grün)
- [x] P7.2 End-to-end ohne LLM (Fallback) verifiziert: Headless 600 + 3000 Ticks stabil
- [x] P7.3 Save/Load-Roundtrip (inkl. GUI-Autosave im Smoke-Test, tick-600-State valid)
- [x] P7.4 tmp/-Cleanup nach Nutzer-Bestätigung der Commits – erledigt: `./tmp/` existiert
      nicht mehr (Venv-/Smoke-/Debug-Skripte entfernt; `tmp/` verbleibt in .gitignore)

## 4. Annahmen (bestätigt vom Nutzer, siehe Chat)
1. Default-LLM: LM-Studio `http://127.0.0.1:1234/v1`, Modell in config.yaml.
2. Simulation taktweise; LLM blockt die Sim nie (Offline-Latch im Client).
3. Saurier als prozedurale Kreaturen im Tierregelsystem.
4. Welten-Speicher: `~/cavemen_welten/` (konfigurierbar via config.yaml).
5. Python >= 3.10, pygame via Nix/pip (in tmp-Venv mit pygame-ce 2.5.8 getestet).

## 5. Fortschrittsprotokoll
- Phase 0–7 implementiert; alle Dateien existieren und sind lauffähig.
- Hinweis Config-Werte: Die konkreten Zahlen in `config.yaml` (u. a. Beeren-Ertrag/-Nachwuchs,
  Fenstergröße, LLM-Port) spiegeln die Ergebnisse späterer Test-/Balancing-Läufe der Software;
  ältere Plan-Zahlen sind historische Stände zum Implementierungszeitpunkt und nicht mehr aktuell.
- Balancierung final: Tier-Cap 12→26 (config.yaml + Defaults), Tierspeeds runter
  (Mammut .3→.2, Bär .4→.25, Wolf .7→.45, Triceratops .5→.3), Jagd-Ertrag
  +25→+30 Sättigung pro Treffer, Beute-Suchradius im Fallback 15→48 Tiles,
  Ruhe-Bedingung Hunger≥60→Hunger≥80 (Jagd wird nicht unterbrochen),
  Startherde 4→8 Tiere. Ergebnis: Stamm stabil über 3000 Ticks (7–9 von ≤10
  überleben, kein Aussterben), Tierbestand konstant am Cap.
- Bugfixes GUI/LLM: Menü bekam ENTER/KP_ENTER/SPACE als Bestätigungstaste
  (vorher nur Maus) – ohne sie war das Starten per Tastatur unmöglich;
  LLMClient bekommt Offline-Latch (`_offline`): nach einem kompletten Timeout
  geben alle weiteren Calls sofort `None` zurück → Simulation blockt nie mehr,
  Fallback-Meldung erscheint genau einmal pro Prozess.
- Verifikation: unittest-Suite grün (T=0); headless `python -m application --headless
  N --no-llm` stabil; GUI-E2E mit SDL_VIDEODRIVER=dummy: ENTER startet Simulation,
  Autosave schreibt gültiges world_1.json (tick 600), QUIT beendet sauber.
- Testumgebung: ./tmp/venv (Python 3.14 via Nix + pygame-ce); Smoke-/Debug-Skripte
  in ./tmp/gui_smoke.py, ./tmp/dbg.py, ./tmp/check_save.py – gehören zum tmp-Cleanup (P7.4).
- Phasen 8 & 9 implementiert und verifiziert (11.10.2026): Phase 8 = explizite Beerensäume
  (`worlds.gather.*` deterministisch in der Welt-Erzeugung, ~14 Büsche; Ernte +9 Sättigung,
  Regrowth ≈ 14 Tage; Renderer-Punkte, HUD "Beeren", Save/Load-Roundtrip und Unit-Tests);
  Phase 9 = manueller Stamms-Aufbau zwischen Menü und Simulation (`gui/setup.py`, WorldSetup):
  4 Spalten Name | Geschlecht | Alter | Prompt + Anzahl-/Start-Zeile, deterministisch
  vorausgefüllt; harte Grenzen erst bei Bestätigung (Name ≤ 8, Prompt via clip(), Alter geclampt
  auf [5..70]); `Simulation.new_world(..., roster=None)` + `_spawn_from_roster`, Legacy-Autopfad
  unverändert. Verifiziert: Unit-Suite grün, headless 600 Ticks stabil, GUI-Smoke geht sauber
  Menü → Setup → Simulation (SDL dummy driver) und beendet sich ohne Fehler.
- Phase 15 GUI-Fixes fertig & verifiziert (14.10.2026): Sidebar-Vitals ohne Überdeckung (vitals_bar_geometry, eigener Zeilenschritt pro HP/STA/HUNGER-Balken, Rendering geclampt am Sidebar-Rand; redundante Prompt-Anzeige entfernt), Setup-Scroll (Mausrad mit Clamping + Auto-Scroll bei Pfeil-/TAB-Navigation + Maus-Hit-Test mit Scroll-Versatz) und zweistufiger Prompt-Editor (Namensliste -> großes Eingabefeld pro Agent, Wheel/PAGEUP-PAGEDOWN/Pfeil-Scroll geclampt; ESC: Editor->Liste, Liste->schließen). Zusätzlich pygame-Versionssicherheit hergestellt: Rect.move() statt Rect+tuple und defensive unicode-Lesung in setup.py (klassisches pygame 2.6.0 und pygame-ce); drei dazugehörige Unit-Tests korrigiert. Suite 56/56 grün via `nix run .#default -- -m unittest discover -s tests` (Python 3.12.7, pygame 2.6.0); Doku README.md + STRUCTURE.md aktualisiert; Simulation/Weltzustand/Save-Format unverändert. (Fallen: `"".isprintable()` ist Python-semantisch True – reine Navigations-Tasten ohne unicode-Payload fallen dadurch in die Textedit-Sektion; daher explizite Leermengenprüfung + sichere Backspace-/Count-/Start-Row-Behandlung in setup.py.)

## 6. Phase 8 – Beeren sammeln + Fischen (abgeschlossen, inkl. ehemals optionalem Fischfang)
- [x] P8.1 Ist-Analyse: `gather` existiert bereits als Aktion (+4 Sättigung/Tick auf
      Gras/Wald, Fallback zielt auf Wald-Tiles im Radius ~8); Grundfunktion erfüllt die
      Anforderung "Essen ohne jagen" aus INSTRUCTIONS.md.
- [x] P8.2 (Empfohlen) Explizite Beerensäume: prozedural deterministisch auf
      Wald-/Gras-Tiles, Menge pro Tile + Nachwuchs nach N Ticks; Config-Bereich
      `worlds.gather.*` (historisch zum Implementierungszeitpunkt max_menge=5, ertrag
      +9 Sättigung pro Sammeln, regrow_ticks ≈ 14 Tage); ohne Beeren kleiner flacher
      Bonus (+2 statt +4). Die Werte wurden später in Test-/Balancing-Läufen angepasst;
      aktueller Stand in config.yaml: berry_count=14, max_amount=6, gather_yield_hunger=8.0,
      regrow_ticks=48 (= 2 Sim-Tage), flat_gather_bonus=2.0.
- [x] P8.3 Fallback bevorzugt Beerensäume; Renderer zeichnet Beeren-Punkte auf den
      Tile-Kacheln; HUD Welt-Leiste zeigt "Beeren: N"; Save/Load-Roundtrip + Unit-Tests
      (Ernte, Nachwuchs, Determinismus).
- [x] P8.4 Headless-Revalidierung 600 Ticks nach Balancierung (Sammel-Faktor ist
      Stabilitätsstütze gegen Verhungern); 3000-Tick-Stabilität bereits Phase 7 belegt.
- [x] P8.5 Fischen an der Wasserfläche als zweite Nahrungsquelle – inzwischen umgesetzt
      (Commit 96dca5b, "Fischfang als neue Nahrungsquelle"): Fisch-Typ im Tierregelsystem
      (`animals/`, aquatisch, driftet im See), Aktion `fish` in `_step_agent` mit
      Cooldown/Erfolgschance über Config-Bereich `agents.fishing.*`, HUD-Zeile "Fish: N",
      Fallback-Auswahl und eigene FishingTests-Suite (Spawn nur im Wasser, Drift/Flucht,
      Hunger-Wiederherstellung, Cooldown). Damit ist das INSTRUCTIONS.md-Beispiel
      "Beeren oder Fische" vollständig abgedeckt.

**Status Phase 8:** Abgeschlossen – inkl. des ehemals optionalen Fischfangs (P8.5).

## 7. Phase 9 – Manuelle Stamms-Erstellung im Menü (vom Nutzer angefordert)
- [x] P9.1 Anforderungsaufnahme: Anzahl + je Agent Name/Geschlecht/**Alter**/Prompt händisch,
      mit vorausgefüllten Vorschlägen; betrifft beide Erstellungs-Pfade
      ("Neue Welt" und explizites "Ueberschreiben"), nicht Laden. Final bestätigt vom Nutzer
      (09.10.2026): Alter wird ebenfalls selbst eingegeben, Setup gilt für beide Erstellungs-
      Pfade, 100-Zeichen-Prompt-Hardcap bleibt in Kraft.
- [x] P9.2 Neues Modul `application/gui/setup.py` (Klasse WorldSetup) + GUI-State
      "setup" in `gui/app.py` zwischen Menü und Sim.
- [x] P9.3 Vorschläge ("voreingetragen"): pro Index i Geschlecht alternierend M/F,
      Name/Eigenschaft via LLM (`make_character`) wenn Endpunkt online, sonst
      deterministisch per Slot-Saatgut (fallback `pick_character`); Alter wird mit 16–34
      vorgeschlagen und ist wie alle Felder frei editierbar; Prompt-Vorfüllung via
      `make_initial_prompt(name, alter, geschlecht, eigenschaft, cap)` – Name/Geschlecht/
      Alter/Prompt sind vier unabhängig handbearbeitbare Felder (keine Auto-Sync).
- [x] P9.4 Eingabe-UX: Zeilen mit Spalten Name | Geschlecht | Alter | Prompt (+ Anzahl-Zeile
      und Start-Zeile); Zeilennavigation (Pfeile/Tab/Mausklick aktiviert Feld), Texteingabe
      über KEYDOWN-Unicode + Backspace, M/F-Umschalten im Geschlechtsfeld, Zifferneingabe
      fürs Alter; +- für Anzahl (1..max_agents_per_world; editierte Felder bleiben beim
      Vergrößern erhalten, neue Zeilen bekommen frische Vorschläge); harte Grenzen bei
      Bestätigung: Name ≤ 8 Zeichen, Prompt ≤ init_max_chars via clip(), Alter geclampt auf
      [agents.age.child_until_years .. agents.age.death_age_limit] (5..70 aus config.yaml),
      Anzeige "n/max" je Feld in der Hinweisleiste; ENTER auf Start-Zeile = bestätigen,
      ESC = zurück zum Menü.
- [x] P9.5 `Simulation.new_world(..., roster=None)` + `_spawn_from_roster(roster)`:
      exakt die eingegebenen Agenten (Name/Geschlecht/Prompt/Alter), Höhlen-Spots und
      Story-/Cooldown-Staggering wie bisher; Alter wird aus der Roster-Spec direkt in
      `age_ticks` (per_year-Umrechnung) überführt statt `rng.uniform(16, 34)` – das Clamping
      auf [5..70] erfolgt im Setup vor dem Spawn, die Sim-Regeln bleiben unangefochten;
      Legacy-Autopfad bleibt unverändert (Headless & Backward-Kompatibilität).
- [x] P9.6 Unit-Tests: Roster-Spawn respektiert Anzahl/Namen/Geschlechter/Age/Prompts,
      Clamping der Alter-Grenzen greift; bestehende Suite tangiert nicht.
- [x] P9.7 Doku: STRUCTURE.md (setup.py-Eintrag), Planstatus, Headless-Sanitylauf
      über neuen Roster-Pfad ohne Regression prüfen.

**Status Phase 9:** Implementiert & verifiziert (11.10.2026) – siehe Fortschrittsprotokoll.

## 8. Phase 10 – INSTRUCTIONS-Abgleich: Konversationen & Laufzeit-Prompt-Edit (11.10.2026)
Systematischer Abgleich von `INSTRUCTIONS.md` mit der Implementierung; alle übrigen Punkte
(NixOS/flake + install.sh, zentrale Config inkl. LLM-Endpunkt und konfigurierbarer Tickrate,
Höhlenstart, 3 Save-Slots, max. 10 Agenten, prozedurale Tiere/Wetter ohne KI, Fortpflanzung
Mann+Frau bei < 10 Mitgliedern mit parametrierbaren Schwellwerten, Essen ohne Jagen via Beeren,
Attribute + persistentes Profil, Init-Prompt ≤ 100 Zeichen inkl. manuell erstellbarem Roster mit
Vorschlägen (Phase 9), Sim-seitige Prompt-Anpassung, Menü/Agenten-Status/Welt-Infos/Top-Down)
sind bereits erfüllt. Zwei echte Lücken wurden geschlossen:
- [x] P10.1 Gap-Analyse INSTRUCTIONS.md vs. Code; fehlende Punkte identifiziert: inter-agentliche
      Konversationen mit Sprechblasen (§3 "Konversationen") und nutzerseitige Prompt-Anpassung zur
      Laufzeit (zweiter Halbsatz von §3 "Laufzeit-Anpassung"). Fischen wurde damals bewusst als
      optional zurückgestellt (P8.5), da das Anforderungsbeispiel "z.B. Sammeln von Beeren oder
      Fischen" durch die Beeren bereits erfüllt ist – umgesetzt wurde es später in Commit
      `96dca5b` (12.10.2026), siehe Phase 8.
- [x] P10.2 `simulation/conversations.py`: max. ein Agenten-Paar pro Tick innerhalb konfigurierbarer
      Manhattan-Distanz, Wahrscheinlichkeit/Cooldown/Bubble-Dauer via neuem Config-Bereich
      `agents.conversation.*` (config.yaml + Defaults); deterministische Dialog-Pools über den seeded
      world-rng (reprozierbar je Seed), optional LLM-generierte Zeilen (`use_llm`, neue Methode
      `LLMClient.conversation_line` mit Strict-JSON-Vertrag und graceful Fallback); Bubble-State ist
      transient am Agenten und wird bewusst nicht serialisiert.
- [x] P10.3 Renderer: Sprechblasen über sprechenden Agenten (Transparenz-Surface, Zeilenumbruch,
      Sichtfenster `bubble_ticks`), `draw_world(..., font=None)` rückwärts-kompatibel.
- [x] P10.4 GUI: `gui/prompt_editor.py` (Klasse PromptEditor) via Taste E im Sim-State; Simulation
      pausiert während der Bearbeitung; Live-Schreibzugriff auf `agent.prompt` mit clip()-Hardcap pro
      Tastenschlag (nie länger als init_max_chars); ESC/ENTER schließt, Änderungen sind sofort Teil des
      Weltzustands und reisen mit Autosaves.
- [x] P10.5 Verifikation: neue Unit-Tests (Konversation-Determinismus + Cooldown; Editor-Cap &
      Live-Edition) laufen grün; GUI-Smoke über kompletten Pfad inkl. Editor-Pause (Menü → Setup → Sim
      → E → ESC → QUIT). Headless-A/B-Lauf (Konversation an/aus): identisches Überlebensverhalten der
      Population → die Phase-10-Änderungen verändern die Survival-Balance nicht. Getrennt festgestellt:
      Beim deterministischen Seed "headless"/Slot 0 stirbt der Stamm durch Tierattacken bereits um
      Tick ~1250 aus (vorbestehende Balancierungseigenschaft, keine Phase-10-Wirkung) – als offener
      Punkt dokumentiert, da INSTRUCTIONS.md kein Überlebensziel verlangt. STRUCTURE.md + Plan aktualisiert.

## 9. Phase 11 – LLM-Pacing & Debug-Output (12.10.2026)
Ziel: Request-Pile-up beim LM-Studio-Endpunkt vermeiden und rohe LLM-Antworten im Terminal debuggen.
- [x] P11.1 `llm.decisions_per_tick` (Default 1, Config-Editor Bereich 1–32): pro Tick maximal N
      LLM-Netzwerk-Calls; aufgeschobene Agents behalten ihren letzten Plan und entscheiden im
      nächsten Tick (kein Stau von Requests am Endpunkt).
- [x] P11.2 Timeout Default 8 s → 30 s (`config.yaml` + Defaults); `LLMClient._last_raw_text` hält die
      rohe Modell-Antwort bereit (vor jedem Versuch neu initialisiert – kein Stale-Leak zwischen Agents).
- [x] P11.3 CLI-Flag `--debug-llm` (GUI und headless): druckt `[LLM-Debug] <Name>: <rohe Antwort> -> <Action>`
      je fälligem Agent auf stdout; Flag wird an Simulation/GUI durchgereicht (`gui/app.py run(cfg, llm_debug)`).
- [x] P11.4 Tests: neue `LLMPacingDebugTests` (Budget limitiert Calls/Tick, Config-Override greift live,
      Debug-Flag druckt die rohe Antwort je Agent via stdout-Capture); Suite 32 → 35 Tests, alle grün.
- [x] P11.5 LIVE-VERIFIKATION GELUNGEN (12.10.2026) via `nix run .#application -- --headless 4 --debug-llm`
      (die Nix-Derivation läuft in einem eigenen Namespace, dort auflösbar; direkter Shell/Python-Zugriff
      auf den Workspace ist durch das FS-Overlay gestört: Name-Lookups auf älteren Inodes → ENOENT).
      Output bestätigt: [LLM-Debug]-Zeilen je fälligem Agent im Format "[LLM-Debug] <Name>: <raw> -> <action>",
      Tick-Budget greift live (Kaya tick 1, Grog verschoben auf späteren Tick), "(no reply from LLM)" bei
      nicht laufendem LM-Studio. Danach: Commit nach Nutzer-Bestätigung + tmp/-Cleanup.

## 10. Phase 12 – Pause-Menü (ESC) während der Simulation (12.10.2026)
Ziel: ESC öffnet in der laufenden Sim ein Pause-Menü; das Ticking wird pausiert. Vom Menü aus:
die Welt speichern und ins Hauptmenü zurückkehren, oder Prompts bearbeiten (alter Taste-E-Weg entfernt).
- [x] P12.1 Neues Modul `gui/pause_menu.py` (`PauseMenu`, Tastenkonventionen wie `menu.py`):
      Weiter / Welt speichern & Hauptmenü / Prompts der Cavemen bearbeiten; ESC=Weiter, ENTER/SPACE/Maus=Bestätigung.
- [x] P12.2 `gui/app.py`: Escape-Routing ersetzt "ESC beendet die App"; Prompt-Editor nur noch vom
      Pause-Menü erreichbar (Taste E entfernt); Ticking bei Editor UND Pause-Menü pausiert; speichern &
      Hauptmenü speichert explizit (SaveError-freundlich) und kehrt zurück inkl. Slotliste-Auffrischung.
- [x] P12.3 `gui/prompt_editor.py`: Docstring/Titel an den neuen Einstieg angepasst ("key E" entfernt).
- [x] P12.4 Tests: neue PauseMenuTests (Navigation/Wrap, ENTER/SPACE/Maus, ESC=resume); Suite 35→38.
      README-Tastentabelle/-Zähler und STRUCTURE.md (Baum + Ablauf) aktualisiert.
- [x] P12.5 Verifikation: Unit-Suite grün (38 Tests, 0.85 s, Exit 0). WICHTIGER BEFUND:
      `tests/test_core.py` Zeile 585 enthielt den Tippfehler `from cavmen.gui.pause_menu`
      (ein 'e' fehlte – Rest des abgebrochenen letzten Jobs); dadurch war die Suite bei jedem
      Start auf import-level rot. Fix: korrekt nach `application.gui...` (damals noch vor der
      Paket-Umbenennung Cavemen → application, Commit 488d7aa). Da die Shell-Namespace-
      Name-Lookups auf alten Inodes weiterhin ENOENT liefern, lief der Lauf über eine frische
      Byte-identische Kopie in `./tmp/run` mit neu angelegtem `./tmp/venv` (Nix-Python 3.14.7 +
      pygame-ce 2.5.8 via Store-pip). Committet als `ad2c766` (12.10.2026); das darauf folgende
      tmp/-Cleanup ist mit P7.4 abgeschlossen.

## 11. Phase 13 – Konversationen: Info-Austausch über Nahrungsquellen (angefordert am 12.10.2026, abgeschlossen)
Quelle: Nutzer-Ergänzung in INSTRUCTIONS.md §3 ("Konversationen"): "Sie sollen sich gegenseitig
darüber informieren, wo es Nahrungsquellen gibt." (Tippfehler 'ifnromieren' wurde beim P12-Commit
korrigiert.) Ziel: Sprechblasen enthalten echte Orts-Infos zu den vorhandenen Beerenbüschen statt nur
allgemeiner Floskeln; deterministisch und offline-sicher wie der Rest der Konversations-Logik.
Ist-Analyse (Stand 12.10.2026): `simulation/conversations.py` kennt drei Pools (_GENERIC_, _HUNGRY_ mit
vager "berries around here!", _WEATHER_), Zeilen werden über einen pro-Tick seeded RNG (`{seed}-chat-{tick}`)
gezogen; LLM-Option via `LLMClient.conversation_line(speaker, listener)` (Strict-JSON). Welt hält die
Büsche in `world.berry_tiles: {(x, y): menge > 0}` (~14 Büsche aus `worlds.gather.berry_count`); Fischen/P8.5
ist eine zweite potenzielle Nahrungsquelle für künftige Zeilen (inzwischen umgesetzt via Commit
`96dca5b`, siehe Phase 8 – aktuelle Food-Hint-Zeilen nennen nur Beeren, Fisch-Hints offen).
- [x] P13.1 Design festgelegt: Richtungsangabe (Himmelsricht-Wort) + Entfernung in Tiles; nächster Busch =
      max Menge, bei Gleichstand geringste Manhattan-Distanz zu beiden Agenten, dann lexikographische
      Tile-Reihenfolge (`_nearest_food_source`, deterministisch je Seed); Trigger: Speaker oder Listener mit
      Hunger > `food_hint_hunger_below` (Default 55) und Chance `food_hint_chance` (0.35); kein Busch im Radius
      → Fallback auf bestehende Pools; Radius `food_radius_tiles` = 24 (<=0 deaktiviert).
- [x] P13.2 Implementierung in `conversations.py`: `_nearest_food_source()` + `_direction_from()` (Himmelsricht-Wort) +
      `_food_hint_line()`, als bevorzugte Auswahl vor den bestehenden Zeilenpools; Config-Keys in `config.yaml`
      und Default in `application/config.py`; deterministische Zeile, LLM-unabhängig.
- [x] P13.3 Optionaler LLM-Pfad: `LLMClient.conversation_line(..., bush_context)` – bei `use_llm=true` wird der
      Buschkontext (Relativposition) als zusätzliche Prompt-Zeile übergeben; Strict-JSON-Vertrag und
      Fallback auf die deterministische Hint-Zeile bleiben unverändert.
- [x] P13.4 Tests: Unit-Tests für `_direction_from`, `_nearest_food_source` (Determinismus je Seed, Radius-
      Einhaltungen, Gleichstandstiebreak), Hint-Zeilen (Format/Hunger-Schwelle) + A/B-Verifizierung: Conversation ON
      vs OFF über 600 Ticks → identische Weltzustände auf allen Sample-Punkten (Seeds 0–8, inkl. Seeds mit
      überlebendem Stamm; Sprechblasen sind reine Anzeige).
- [x] P13.5 Doku (STRUCTURE.md + Plan); Commit nach Nutzer-Bestätigung: `7ba5e4a`
      – "Phase 13 – Konversationen teilen Nahrungsquellen-Infos";
      der zugehörige Wetter-Regressions-Fix wurde separat in Commit `c70cbeb` (14.10.2026) nachgezogen.

**Status Phase 13:** Abgeschlossen am 12.10.2026, Unit-Tests grün, A/B-Lauf bestätigt Nicht-Einfluss auf
Regeln/Weltzustand; Committet als `7ba5e4a` (Commit-Datum laut Git-Historie 14.10.2026). **Zusatzbefund während der Verifikation (außerhalb des P13-Spektrums):** `_pick_weather` in
`rules.py` fehlte seit Commit `96dca5b` die `break`-Anweisung nach dem gewichteten Roll – dadurch landete jeder
Wetter-Roll auf dem letzten Konfig-State ("storm") und das Wetter stand permanent, was zu frühem Verhungern des
Stamms in Headless-Läufen führte. Behoben durch Wiederherstellung der `break` (Original-Verhalten von Commit
`0526b8a`, identisch zur Referenzimplementierung `Weather.step`) + neuer Regressionstest
`test_weather_state_machine_cycles_across_states` in `tests/test_core.py`.

## 12. Phase 14 – Weltinfos-Panel links neben dem Canvas (angefordert am 12.10.2026, abgeschlossen am 14.10.2026)
Anforderung: "Die Anzeige der Weltinformationen soll links neben dem Canvas platziert werden, in dem die
Welt angezeigt wird, um Lesbarkeit zu steigern." Ist-Analyse: aktuell zeichnen `gui/hud.py::draw_top_bar`
(eine einzelne Zeile oben über/durch das Canvas: Tag/Wetter/Stamm/Tiere/Fische/Beeren) und `draw_panel`
(das Agenten-Panel) in die Bildfläche; Fenster-Geometrie kommt aus `gui/app.py`.
- [x] P14.1 Layout-Design: feste linke Spalte (z. B. 260–300 px) außerhalb des Welt-Renders für die
      Weltinfos, zeilenweise statt als einzelne kompakte Zeile (bessere Lesbarkeit); Canvas-Offset in
      `renderer.py`/`app.py` entsprechend verschieben und Fensterbreite anpassen; Agenten-Panel bleibt
      rechts unten im Viewport, es sei denn, du möchtest es ebenfalls links – Entscheidung bei P14.1.
- [x] P14.2 Implementierung: `gui/hud.py` (neue/separierte `draw_side_panel` + Umzug der Top-Bar-Inhalte),
      Geometrie in `gui/app.py`, Renderer-Koordinatenversatz; Kamera-Follow und Bubble-Sprites bleiben
      unverändert relativ zum Welt-Viewport.
- [x] P14.3 Verifikation: Unit-/Smoke-Test für die Layout-Fakten (Spalten-Breiten, keine Überlappung mit
      dem Canvas), GUI-Smoke über den Dummy-Video-Treiber (Menü → Setup → Sim → ESC-Pause → QUIT); Suite
      grün; Doku (README-Tasten/Ansicht + STRUCTURE.md) aktualisieren.
- [x] P14.4 Commit nach Nutzer-Bestätigung: `6b7345e` (14.10.2026) – "Phase 14: fixed left sidebar for world info + canvas offset (offset_x)".

**Status Phase 14:** Abgeschlossen am 14.10.2026. hud.py umgeschrieben: draw_top_bar/draw_panel ersetzt durch feste linke Sidebar (draw_side_panel: Weltinfos zeilenweise + Agent-Panel), Geometrie-Clamping via side_panel_width() (MIN_PANEL_W=120, Canvas ≥80 px); renderer.draw_world(..., offset_x) verschiebt den gesamten Welt-Viewport nach rechts; Breite aus gui.side_panel_w in config.yaml und application/config.py (damals noch cavmen/, Default 300 px). Verifikation: 3 neue Layout-Unit-Tests (SidePanelLayoutTests), Suite 48/48 grün, plus Headless-GUI-Smoke (SDL_VIDEODRIVER=dummy, ein voller Frame mit realer Simulation). Zusatzbefund: Tippfehler cavmen in Log-Strings von llm/client.py und in einem Test-Kommentar behoben.


## 13. Phase 15 – GUI-Bugfixes & UX-Verbesserungen (angefordert am 14.10.2026)
Anforderung: vier nutzerseitig sichtbare Defekte/UX-Schwächen in den bestehenden Screens
beheben; Simulation, Weltzustand und Save-Format bleiben unverändert.
Ist-Analyse (im Code verifiziert):
- `gui/hud.py::_draw_agent_entries`: alle drei Vitals-Zeilen (HP/STA/HUNGER) werden auf
  derselben y-Koordinate gezeichnet – die zuletzt gezeichnete Hunger-Leiste samt Label
  überdeckt damit die HP-/Stamina-Leisten; der Balken-Start (x+46) kollidiert zusätzlich mit
  dem breiteren "HUNGER"-Labeltext. → Einträge wurden durch die Überdeckung unlesbar.
- Das Side-Panel zeigte zudem den Prompt des gewählten Cavemen ("Prompt:"-Abschnitt); das ist
  redundant, weil der Prompt über Pause-Menü → modaler Laufzeit-Prompt-Editor steuerbar ist.
- `gui/setup.py`: kein Handling dafür, wenn die Zeilenliste (Anzahl + 10 Agenten + Start-Zeile)
  in die Fensterhöhe nicht mehr passt – untere Zeilen laufen aus dem Sichtbereich (kein Scroll).
- `gui/prompt_editor.py`: alle Namen samt vollständigen Prompts auf einem Bildschirm ohne
  individuelle Auswahl; lange Prompts übersteigen die Fensterhöhe ohne Scrollmöglichkeit.

- [x] P15.1 Overlap-Fix Side-Panel (`hud.py`): jede HP/STA/HUNGER-Zeile erhält einen eigenen
      vertikalen Schritt, der Statusbalken beginnt hinter dem breitesten Labeltext und wird
      pro Zeile zentriert; zeichnen am unteren Sidebar-Rand geclampt → kein Eintrag deckt mehr
      andere ab (reine Geometrie `vitals_bar_geometry()` unit-testbar).
- [x] P15.2 Prompt-Anzeige aus dem Side-Panel entfernen (Steuerung läuft über das Pause-Menü);
      "Life story" bleibt; Docstring von `hud.py` + STRUCTURE.md aktualisieren.
- [x] P15.3 Listenoverflow im Dialog zur neuen Welt (`setup.py`): vertikales Scrollen der
      Zeilenliste via Maus-Rad, Auto-Scroll auf das aktive Feld bei Pfeil-/TAB-Navigation,
      Maus-Hit-Test mit Scroll-Versatz; Hinzeile um "Wheel=scroll" erweitert.
- [x] P15.4 Zweistufiger Prompt-Editor (`prompt_editor.py`): Stufe 1 = reine Namensliste
      (Pfeiltasten/Maus); Klick oder ENTER auf einen Namen öffnet Stufe 2: großes Eingabefeld
      für genau diesen Agenten mit vollständigem, zeilenweise umgebrochenem Prompt; passt der
      Inhalt nicht in die Fensterhöhe, vertikales Scrollen (Mausrad/PAGEUP-PAGEDOWN/Ober-Unter);
      Live-Schreibzugriff mit clip()-Hardcap bleibt erhalten; ESC-Hierarchie: Editor → zurück zur
      Namensliste, Liste → komplett schließen.
- [x] P15.5 Verifikation: neue Unit-Tests (Vitals-Balken-Geometrie ohne Overlap, Setup-Scroll
      Clamping/Auto-Scroll/Hit-Test mit Versatz, Zweistufen-Flow inkl. "Tipp nur im Editor",
      Wheel-Clamp); komplette Suite grün; README + STRUCTURE.md aktualisieren.
- [x] P15.6 Commit nach Nutzer-Bestätigung: `d0ad486` (14.10.2026) – "Phase 15: GUI-Fixes – Sidebar-Vitals ohne Overlap, Setup-Scroll, zweistufiger Prompt-Editor; pygame-Versionssicherheit (.move(), unicode-defensiv), isprintable('')-Fix; Doku + Tests aktualisiert (56/56 grün)".

**Status Phase 15:** Abgeschlossen am 14.10.2026 – P15.1–P15.5 umgesetzt und verifiziert (Suite 56/56 grün; Details im Fortschrittsprotokoll); Committet als `d0ad486`.



## 16. Phase 16 – Seeding bei Welt-Erstellung (angefordert am 15.10.2026)
Anforderung (INSTRUCTIONS.md §2 "Seeding"): beim Erstellen einer Welt soll ein Seed eingegeben werden können, um die Generierung konsistent/reproduzierbar zu machen – leichter testbar als jedes Mal eine neue zufällige Welt.
Ist-Analyse: Die Welt-Generierung war bereits seed-basiert (`World(cfg, seed=...)`, deterministisch; fehlender Seed ⇒ frischer Zufallsseed), aber der User konnte den Seed nirgends eingeben – GUI-Setup und CLI erzeugten stets neue Zufallswelten.
- [x] P16.1 `gui/setup.py`: neue editierbare **Seed-Zeile** (Zeilenindex 1) zwischen Anzahl- und Agenten-Zeilen; deterministisch pro Screen vorausgefüllt mit einem frischen Zufallswert (`random.randrange(1 << 30)`), sodass Schnellstart via ENTER sofort reproducible ist; Ziffern-Eingabe mit Backspace und hartem Cap auf max. 10 Stellen (passt sicher in `< 2**30`); leer/ungültig ⇒ `None` = frischer Zufallsseed wie bisher; `_confirm()` liefert zusätzlich `"seed"` (int|None).
- [x] P16.2 `gui/app.py`: `_start_simulation(..., seed=...)` akzeptiert den Seed und leitet ihn an `Simulation.new_world` weiter (neue & überschriebene Welten); der Load-Pfad bleibt unverändert. Alle bestehenden Callsites in app.py mit Keyword-Argumenten aktualisiert.
- [x] P16.3 CLI: neues Argument **`--seed N`** (`__main__.py`, `int`) für reproducible Welt-Erzeugung im Headless-/GUI-Modus – deterministische Reproduktion auch ohne GUI.
- [x] P16.4 Beobachtbarkeit: Seed wird im Hauptmenü bei Load-Items angezeigt ("Load World 3 – <name> · Day X – Seed N"); dazu liefert `save_load.list_slots()` das gespeicherte `"seed"` aus dem Save (bereits via `World.to_dict` serialisiert, kein neues Save-Format).
- [x] P16.5 Verifikation: 5 neue Unit-Tests (`Phase16SeedingTests`: Seed-Zeile + TAB-Reihenfolge, Ziffern-Cap/Backspace, Confirm-Parsing mit Fallback auf None, identische Simulation bei gleichem Seed für Tiles/Beeren/Stamm/Tiere inkl. Gegenprüfung mit anderem Seed, Menü-Anzeige des gespeicherten Seeds); bestehende Phase-15-Layout-/Navigationstests an die neue Zeilenanordnung angepasst (Start-Zeile jetzt `count + 2`). Suite **61/61 grün** via `nix run .#default -- -m unittest discover -s tests` (Python 3.12.7, pygame 2.6.0). Live-Check: zwei Headless-Läufe mit gleichem Seed byte-identisch, Lauf ohne Seed weicht ab. Doku README.md + STRUCTURE.md aktualisiert (Feature-Liste, CLI-Tabelle `--seed N`, Test-Zähler, Setup-/Headless-Beschreibungen).

**Status Phase 16:** Abgeschlossen am 15.10.2026 – P16.1–P16.5 umgesetzt und verifiziert (Suite 61/61 grün, Live-Reproduzierbarkeit nachgewiesen); wartet auf Nutzer-Bestätigung zum Commit.

## 17. Phase 17 – Food Storage & Inventar je Caveman (INSTRUCTIONS.md §2 "Storage", angefordert am 15.10.2026)
Anforderung: *Cavemen store leftover food in the cave; every food source generates an additional amount of food according to how dangerous it is to collect; limited inventory per caveman; deposit into the cave's infinite shared storage for everyone to consume; cavemen can also eat from their inventory and give food to others directly.*

Ist-Analyse: Aktuell wird jede Nahrungsaktion sofort in Sättigung umgewandelt (`hunger_bonus` in `_step_agent`) – es existiert weder eine speicherbare Menge, kein persönliches Inventar noch ein gemeinsamer Höhlen-Speicher. Aktionswortschatz `{move, hunt, gather, fish, rest}` (LLM-Grammatik `llm/client.py`, deterministische Fallback-Regeln `llm/fallback.py`). HUD zeigt nur Vitals; Save-Format v1 kennt keine Storage-Keys → Legacy-Kompatibilität nötig.

### 17a. Design (empfohlen – Verwertungsmodell vom Nutzer am 15.10.2026 bestätigt)
**Einheitenmodell:** atomare Ganze "Food Units". Gesammelte Nahrung geht **erst in das persönliche Inventar**; Sättigung entsteht **nur durch die explizite `eat`-Aktion** (Voll-Inventar-Modell, Nutzerentscheidung 1/3). Jede erfolgreiche Nahrungsaktion erzeugt dabei `units_by_source` Einheiten – skaliert nach Sammelgefahr: Beeren=1 (niedrig), flaches Sammeln=1 (niedrig), Fischen=2 (mittel), Jagd=3 (hoch). Die bisherige **Sofort-Sättigung (`hunger_bonus`) wird dadurch ersetzt**, nicht ergänzt → netto weniger Sättigung pro Takt; Gegensteuerung über die Config-Knobs `units_by_source` / `eat_restore_per_unit` (siehe P17.7 Balance-Check), keine Codeänderungen nötig.

**Konfiguration** – neuer Block `agents.storage` in config.yaml + Spiegel-Defaults in config.py (englische Kommentare, Erklärung Danger→Units):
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

**Neue Aktionen** (in `ACTIONS` von llm/client.py + Verb-Handling in `_step_agent`):
- `eat`: 1 Einheit aus dem persönlichen Inventar ⇒ Hunger += eat_restore_per_unit. Bei leerem Inventar UND Caveman auf Höhlen-Tile: 1 Einheit aus dem geteilten `world.cave_storage` (shared, "for everyone"). Außerhalb der Höhle mit leeren Händen: no-op.
- `deposit`: nur auf Höhlen-Tiles: gesamtes persönliches Inventar → `world.cave_storage`; gedrosselter Story-Eintrag ("stored N food in the cave").
- `give`: 1 Einheit an den **nächstgelegenen** lebenden Caveman innerhalb give_radius (Gleichstand ⇒ hungerndster; Empfänger muss Inventarplatz haben); kein berechtigter Empfänger ⇒ no-op; kurze Story-Einträge bei beiden.

**Weitere Regeln:**
- Überlauf über das Inventar-Cap: wird nur in der Höhle automatisch deponiert, sonst verloren (deterministisch, dokumentiert).
- Tod: Inventar eines verstorbenen Cavemen geht verloren (keine Vererbung in die Höhle – bewusst simpel).
- Serialisierung: `inventory_units` (Agent) + `cave_storage` (World); Save-Version 1 → 2; Legacy-Saves ⇒ Default 0 via `.get()`, kein Migrations-Skript nötig.

### 17b. Subtasks
- [ ] P17.0 Offene Designentscheidungen mit dem Nutzer finalisieren (siehe 17c)
- [ ] P17.1 State & Config: `agents/agent.py` (`inventory_units` inkl. to_dict/from_dict), `world/generation.py` (`cave_storage`, Version-Bump, Legacy-Default), config.yaml + Defaults in config.py (`agents.storage`)
- [ ] P17.2 Regelengine `simulation/rules.py`: Unit-Erzeugung je Source beim erfolgreichen gather/hunt/fish im `_step_agent`; **bisherige Sofort-Sättigung (`hunger_bonus`) wird entfernt** (ersetzt durch das Inventar-Modell), Bewegungs-/Stamina-Kosten bleiben unverändert; Verb-Handling `eat`/`deposit`/`give` inkl. Radius-/Höhlen-Checks, Cap und gedrosselten Story-Einträgen; neue Deltas in STAMINA_DELTA/HUNGER_DELTA (eat = Sättigungsgewinn, keine Ausdauer-Kosten)
- [ ] P17.3 `llm/fallback.py`: deterministische Prioritäten (Offline-Modus muss mit der neuen Nahrung ebenfalls überleben) – in Höhle + volles Inventar ⇒ deposit; Hunger < 100 und (inv > 0 oder (in Höhle & store > 0)) ⇒ eat; sehr hungriger Nachbar im Radius (Hunger < 25) + eigenes inv ≥ Cap/2 ⇒ give; sonst Nachschub: bestehende Suchlogik für Beeren/Fischen/Jagen wird wiederverwendet, der Trigger wechselt aber von Hunger-Schwelle auf Inventarfüllstand (Nachschub solange inv < cap), Priorität Beeren → Fischen → Jagen wie bisher dokumentiert; betroffene Fallback-Tests anpassen
- [ ] P17.4 `llm/client.py`: ACTIONS um `eat`/`deposit`/`give` erweitern, SYSTEM_PROMPT beschreibt Storage-/Inventarregeln, decide_action-Kontextzeile erhält "Inventory X/cap, cave store Z, inside cave: yes/no"; optional `prompts.adapt_prompt`-Extra "Cave store N" nur bei Cavemännern in der Höhle (100-Zeichen-Cap beachten)
- [ ] P17.5 `gui/hud.py`: Weltinfo-Block erhält neue Zeile "Cave food: N"; Agenten-Zeilen bekommen "(food n)" an die Namenszeile angehängt – **keine Geometrieänderung**, Phase-15-Layout bleibt stabil, nur String-Tests
- [ ] P17.6 Headless-Observierbarkeit `simulation/game_loop.py`: periodische Snapshot-Zeilen um Höhlenspeicher + gesamt Inventar erweitern; CLI/`--debug-llm` unverändert
- [ ] P17.7 Tests & Verifikation: neue Unit-Tests (Yields pro Gefahrenstufe, Cap-/Überlauf mit und ohne Höhle, deposit-Höhlen-Gate, eat aus Inventar vs. gemeinsamem Store außerhalb der Höhle, give-Zielwahl/Cap/no-op inkl. Story-Einträge, Save-Roundtrip v2 inkl. Legacy-Default); komplette Suite grün via `nix run .#default -- -m unittest discover -s tests`; Headless-A/B-Läufe (gleicher Seed): Determinismus & Crashfreiheit **plus** Balance-Vergleich alt vs. neue Nahrungslogik (Hunger-/Sterbestatistik; bei deutlich mehr Verhungern `units_by_source`/`eat_restore_per_unit` nachjustieren – nur Config, kein Code); GUI-Smoke-Frame (SDL_VIDEODRIVER=dummy)
- [ ] P17.8 Doku: STRUCTURE.md (agents/rules/config/Serialisierung + Phase-17-Zeile), README.md Feature-Liste, Status in diesem Plan aktualisieren; Commit erst nach Nutzer-Bestätigung

### 17c. Designentscheidungen (Punkt 1 entschieden; Punkte 2–3 offen mit oben genanntem Default)
1. **Verwertungsmodell – entschieden am 15.10.2026: Voll-Inventar-Modell** (Nahrung geht erst in das persönliche Inventar, Sättigung nur durch explizites `eat`; die bisherige Sofort-Sättigung wird ersetzt; Details Design-Abschnitt 17a).
2. **Yield pro Tierart** (z.B. Wolf 2 / Bär 4 / Mammut 6) statt generischem `hunt: 3`? Default: generisch; optional als Tabelle in config.yaml.
3. **Fallback-`give`:** Schwellen wie oben (Nachbar-Hunger < 25, eigenes Inventar ≥ Cap/2)?

Optionale Erweiterungen (bewusst NICHT in dieser Phase): Konversations-Hints zum Höhlenspeicher, Speicher-Anzeige im Pause-Menü, pro-Tier-Yield-Tabelle.
