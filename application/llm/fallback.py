"""Deterministic fallback behaviour for when no LLM endpoint answers.

Guarantees that the simulation keeps running (hunger, aging, reproduction)
even completely offline. The logic is deliberately simple rule prioritisation:
stamina recovery, hunting nearest prey, gathering near forest, going home.
"""
from ..agents.prompts import pick_character
from ..world.generation import CAVE, FOREST, WATER


def _step_toward(x: int, y: int, tx: int, ty: int):
    """One cardinal step from (x,y) toward target (tx,ty); 0/0 when at target."""
    dx = 0 if x == tx else (1 if tx > x else -1)
    dy = 0 if y == ty else (1 if ty > y else -1)
    return dx, dy


def fallback_character(rng, gender: str) -> dict:
    """Seeded name/trait generation used instead of the LLM for new agents."""
    name, trait = pick_character(rng, gender)
    return {"name": name, "trait": trait}


def fallback_action(agent, world) -> dict:
    """Choose a valid action dict for one tick without any LLM call.

    Phase 17 full-inventory model: gathering/hunting/fishing only fills the personal
    food inventory; satiety comes exclusively from eating stored units (own inventory
    first, then the shared cave store while inside the cave). Priority chain per
    plans/PLAN-cavemen.md P17.3.
    """
    cfg = world.cfg
    cap = max(1, int(cfg.get("agents.storage.inventory_cap_units", 12)))
    in_cave = world.tile(agent.x, agent.y) == CAVE

    # 1) exhausted or very safe & well fed -> rest at the spot
    if agent.stamina < 20.0 and agent.hunger >= 80.0:
        return {"action": "rest", "dx": 0, "dy": 0}
    # 2) plenty of inventory inside the cave -> dump the surplus into the shared store
    if in_cave and agent.inventory_units >= max(1, cap // 2):
        return {"action": "deposit", "dx": 0, "dy": 0}
    # 3) hungry with stored food (or standing at a non-empty shared store) -> eat.
    #    Reserve mode: a near-full pack outside the cave is NOT eaten down on the way
    #    home; step 4b walks it to the cave for depositing instead. Hunger must be safe
    #    enough to survive the trip (starvation floor sits at 20).
    reserve_for_trip_home = (not in_cave and agent.inventory_units >= int(cap * 3 / 4)
                             and agent.hunger >= 60.0)
    if not reserve_for_trip_home and agent.hunger < 100.0 \
            and (agent.inventory_units > 0 or (in_cave and world.cave_storage >= 1)):
        return {"action": "eat", "dx": 0, "dy": 0}
    # 4) carrying plenty of food while a starving neighbour is nearby -> give directly
    radius = max(0, int(cfg.get("agents.storage.give_radius_tiles", 4)))
    starving = [a for a in world.agents
                if a.alive and a.uid != agent.uid
                and abs(a.x - agent.x) + abs(a.y - agent.y) <= radius
                and a.hunger < 25.0 and a.inventory_units < cap]
    if starving and agent.inventory_units >= cap // 2:
        return {"action": "give", "dx": 0, "dy": 0}
    # 4b) nearly full inventory outside the cave -> head home and deposit the surplus
    cx, cy = world.cave_center
    if not in_cave and agent.inventory_units >= int(cap * 3 / 4):
        if (agent.x, agent.y) != (cx, cy):
            dx, dy = _step_toward(agent.x, agent.y, cx, cy)
            return {"action": "move", "dx": dx, "dy": dy}
    # 4c) starving outside the cave with an empty pack -> walk home to eat from the shared store;
    #     camping on depleted local sources starves, while a stocked pantry refills faster.
    if not in_cave and agent.inventory_units == 0 and agent.hunger < 45.0:
        cx, cy = world.cave_center
        if (agent.x, agent.y) != (cx, cy):
            dx, dy = _step_toward(agent.x, agent.y, cx, cy)
            return {"action": "move", "dx": dx, "dy": dy}
    # 5) restock the inventory while it is below the cap (berries -> flat gather -> fish -> hunt)
    if agent.inventory_units < cap:
        target = None
        best = 10 ** 9
        # berries are only chased within a local radius; running across the whole map
        # to one depleted bush starves agents, so local sources win below.
        berry_radius = max(0, int(cfg.get("agents.storage.berry_search_radius_tiles", 16)))
        for pos, amount in world.berry_tiles.items():
            if amount > 0:
                dist = abs(pos[0] - agent.x) + abs(pos[1] - agent.y)
                if dist < best and dist <= berry_radius:
                    best, target = dist, (int(pos[0]), int(pos[1]))
        if target is None:   # legacy behaviour: flat gather on nearby forest tiles
            best = 9
            for y in range(max(0, agent.y - 8), min(world.h, agent.y + 9)):
                for x in range(max(0, agent.x - 8), min(world.w, agent.x + 9)):
                    if world.tile(x, y) == FOREST:
                        dist = abs(x - agent.x) + abs(y - agent.y)
                        if dist < best:
                            best, target = dist, (x, y)
        if target is not None:
            if best <= 1:
                return {"action": "gather", "dx": 0, "dy": 0}
            dx, dy = _step_toward(agent.x, agent.y, *target)
            return {"action": "move", "dx": dx, "dy": dy}
        # 5b) no berry target: fish at a lake shore. Kept BELOW gathering so berry
        #     bushes stay the priority food source (preserves fallback tests).
        shore = None
        best = 10 ** 9
        for y in range(max(0, agent.y - 12), min(world.h, agent.y + 13)):
            for x in range(max(0, agent.x - 12), min(world.w, agent.x + 13)):
                if not world.walkable(x, y):
                    continue
                touching_water = any(
                    world.in_bounds(x + dx, y + dy) and world.tile(x + dx, y + dy) == WATER
                    for dx in (-1, 0, 1) for dy in (-1, 0, 1))
                if not touching_water:
                    continue
                dist = abs(x - agent.x) + abs(y - agent.y)
                if dist < best:
                    best, shore = dist, (x, y)
        if shore is not None:
            if best <= 1:
                return {"action": "fish", "dx": 0, "dy": 0}
            dx, dy = _step_toward(agent.x, agent.y, *shore)
            return {"action": "move", "dx": dx, "dy": dy}
        # 5c) last resort: hunt the nearest prey within sight.
        prey = None
        best = 48
        for animal in world.animals:
            if not animal.alive:
                continue
            dist = abs(animal.x - agent.x) + abs(animal.y - agent.y)
            if dist < best:
                best, prey = dist, animal
        if prey is not None:
            if best <= 1:
                return {"action": "hunt", "dx": 0, "dy": 0}
            dx, dy = _step_toward(agent.x, agent.y, prey.x, prey.y)
            return {"action": "move", "dx": dx, "dy": dy}
    # 6) head back to the cave and rest there
    cx, cy = world.cave_center
    if (agent.x, agent.y) != (cx, cy):
        dx, dy = _step_toward(agent.x, agent.y, cx, cy)
        return {"action": "move", "dx": dx, "dy": dy}
    return {"action": "rest", "dx": 0, "dy": 0}
