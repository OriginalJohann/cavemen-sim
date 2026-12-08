"""OpenAI-compatible LLM client for agent decisions.

Works with local providers (e.g. LM-Studio) and external OpenAI-compatible
endpoints via configurable base_url/api_key/model. Failures degrade gently:
every method returns None instead of raising, so the simulation continues
with deterministic fallback behaviour (user-friendly, no stack traces).
"""
import json
import re
import urllib.request

from ..world.generation import CAVE

ACTIONS = {"move", "hunt", "gather", "rest", "fish", "eat", "deposit", "give"}   # Phase 17 adds the storage verbs
SYSTEM_PROMPT = (
    'You steer one caveman in a top-down survival simulation. '
    'Reply with STRICT JSON only: {"action": "move|hunt|gather|rest|fish|eat|deposit|give", '
    '"dx": -1/0/1, "dy": -1/0/1}. Food you gather/hunt/fish goes into your inventory; '
    'satiety comes only from eating: use "eat" to consume one stored unit. Inside the cave you can '
    '"deposit" your whole inventory into the shared store (and eat from it) or "give" one unit to a nearby caveman. '
    "rest to recover stamina.")


def _valid_action(parsed) -> dict | None:
    """Validate an LLM answer against the fixed action grammar."""
    if not isinstance(parsed, dict):
        return None
    action = parsed.get("action")
    dx, dy = parsed.get("dx", 0), parsed.get("dy", 0)
    if action not in ACTIONS:
        return None
    try:
        dx, dy = int(dx), int(dy)
    except (TypeError, ValueError):
        dx, dy = 0, 0
    if not (-1 <= dx <= 1 and -1 <= dy <= 1):
        return None
    if action in ("rest", "eat", "deposit", "give"):   # stationary verbs never move (Phase 17)
        dx = dy = 0
    return {"action": str(action), "dx": dx, "dy": dy}


class LLMClient:
    def __init__(self, cfg):
        self.cfg = cfg
        base = str(cfg.get("llm.base_url", "http://127.0.0.1:1234/v1")).rstrip("/")
        if not base.endswith("/chat/completions"):
            base += "/chat/completions"
        self.url = base
        self.api_key = str(cfg.get("llm.api_key", "") or "")
        self.model = str(cfg.get("llm.model", "local-model"))
        self.timeout = float(cfg.get("llm.timeout_s", 30))
        self.retries = max(0, int(cfg.get("llm.max_retries", 2)))
        # Offline latch: once the endpoint fully fails we never block the
        # simulation again - all further calls return immediately so the sim
        # keeps running at full speed in fallback mode.
        self._offline = False

    def _post(self, messages):
        if self._offline:
            # endpoint already known to be dead -> instant fallback, no waiting
            return None
        payload = {"model": self.model, "messages": messages,
                   "max_tokens": int(self.cfg.get("llm.max_tokens", 300)),
                   "temperature": 0.7}
        data = json.dumps(payload).encode("utf-8")
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        urls = [self.url]
        # LM-Studio serves its OpenAI-compatible API under /v1/; when the configured
        # root lacks that prefix, try the /v1 variant automatically before giving up.
        if "/chat/completions" in self.url and "/v1/" not in self.url:
            urls.append(self.url.replace("/chat/completions", "/v1/chat/completions"))
        last_error = "unknown"
        self._last_raw_text = ""   # raw LLM reply of this request for --debug-llm printing in run_tick; reset per call
        for url in urls:
            for _ in range(max(1, self.retries + 1)):
                try:
                    req = urllib.request.Request(url, data=data, headers=headers)
                    with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                        body = json.loads(resp.read().decode("utf-8"))
                    content = body["choices"][0]["message"]["content"]
                    self._last_raw_text = content if isinstance(content, str) else ""   # keep raw reply for --debug-llm output
                    return self._extract_json(content)
                except Exception as exc:   # graceful degradation, never crash the sim
                    last_error = str(exc)
        if last_error == "'choices'":
            # server answered but with a non-OpenAI payload -> usually a wrong path prefix
            print(f"[cavemen] LLM endpoint {urls[0]} answered without 'choices' - check base_url in "
                  "config.yaml (LM-Studio needs e.g. http://127.0.0.1:1234/v1). Fallback mode active.")
        else:
            print(f"[cavemen] LLM endpoint not reachable ({last_error}); fallback mode active.")
        self._offline = True   # latched: subsequent calls skip the network entirely
        return None

    @staticmethod
    def _extract_json(text: str):
        """Pull a JSON object out of an LLM answer (code fences tolerated)."""
        if not isinstance(text, str):
            return None
        text = text.strip()
        match = re.search(r"\{.*?\}", text, flags=re.DOTALL)
        candidate = match.group(0) if match else text
        try:
            return json.loads(candidate)
        except ValueError:
            return None

    def decide_action(self, agent, world):
        """Ask the LLM for the agent's next action; returns dict or None."""
        cfg = self.cfg
        age_years = int(agent.age_years(cfg))
        # Phase 17: the model sees its food inventory and the cave store so it can eat/deposit
        cap = max(1, int(cfg.get("agents.storage.inventory_cap_units", 12)))
        in_cave = world.tile(agent.x, agent.y) == CAVE
        state = (f"{agent.prompt} | HP {round(agent.hp)}, Stamina {round(agent.stamina)}, "
                 f"Hunger {round(agent.hunger)}%, day {world.day_number()}, "
                 f"weather {world.weather['state']} | Food inventory {agent.inventory_units}/{cap}, "
                 f"cave store {int(world.cave_storage)} units (in the cave: {'yes' if in_cave else 'no'})")
        user = (
            "Decide this caveman's action now.\n"
            f"State: {state}\n"
            'Nearby hints: use dx/dy to step toward food or away from danger.'
        )
        parsed = self._post([
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user},
        ])
        return _valid_action(parsed)

    def make_character(self, gender: str):
        """Ask the LLM for a name + personality trait; returns dict or None."""
        word = "male" if gender == "m" else "female"
        user = (
            f'Create an individual caveman character ({word}). Reply with STRICT '
            'JSON only: {"name": string max 8 chars, "trait": one personality word}.'
        )
        parsed = self._post([
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user},
        ])
        if not isinstance(parsed, dict):
            return None
        name = str(parsed.get("name", "")).strip()[:8]
        trait = str(parsed.get("trait", "")).strip()[:12]
        if not name or not trait:
            return None
        return {"name": name, "trait": trait}

    def conversation_line(self, speaker, listener, food_hint=None):
        """Ask the LLM for one short caveman line; returns str or None.

        Used only when `agents.conversation.use_llm` is enabled; failures
        degrade to None so the deterministic dialogue pools take over.
        `food_hint` (optional) passes a nearby berry-bush fact (direction + distance)
        as context so the model can share real food-source info; the strict-JSON
        contract and 60-char cap stay unchanged either way.
        """
        user = (
            f"{speaker.name} says something to {listener.name}. "
            f"Hunger {int(speaker.hunger)}%, age {int(speaker.age_years(self.cfg))} years.\n"
        )
        if food_hint:                       # Phase 13 context line, only when a bush was found
            user += f"Nearby fact worth mentioning when it fits: {food_hint}\n"
        user += (
            'Reply with STRICT JSON only: {"line": string, max 60 chars, in English, '
            "one short caveman-flavoured sentence."
        )
        parsed = self._post([
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user},
        ])
        if not isinstance(parsed, dict):
            return None
        line = str(parsed.get("line", "")).strip()[:60]
        return line or None
