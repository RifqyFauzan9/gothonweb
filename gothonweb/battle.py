import random


USER_MAX_HP = 80
USER_MAX_STAMINA = 50
GOTHON_MAX_HP = 90
MAX_HEALS = 2
DANGER_THRESHOLD = int(USER_MAX_HP * 0.25)


def clamp(val, low, high):
    return max(low, min(high, val))


def init_state():
    return {
        "user_hp": USER_MAX_HP,
        "user_stamina": USER_MAX_STAMINA,
        "gothon_hp": GOTHON_MAX_HP,
        "heals_left": MAX_HEALS,
        "round": 1,
        "defending": False,
    }


def user_attack(state):
    stamina = state["user_stamina"]
    base = random.randint(12, 20)
    fatigue = 0.6 if stamina < 15 else 1.0
    miss = stamina < 8 and random.random() < 0.25
    damage = 0 if miss else int(base * fatigue)
    state["user_stamina"] = clamp(stamina - 6, 0, USER_MAX_STAMINA)

    if miss:
        narrative = "Your swing wavers—exhaustion makes the strike miss."
    else:
        narrative = f"You carve through the red haze and hit the Gothon (-{damage} HP)."
        state["gothon_hp"] = clamp(state["gothon_hp"] - damage, 0, GOTHON_MAX_HP)

    if state["user_stamina"] < 12:
        narrative += " Stamina is fading; your breath turns ragged."

    return narrative


def user_defend(state):
    stamina = state["user_stamina"]
    effectiveness = 0.6 if stamina >= 18 else 0.35
    state["defending"] = True
    state["user_stamina"] = clamp(stamina - 5, 0, USER_MAX_STAMINA)
    note = "Energy shield hums, bracing for impact." if effectiveness >= 0.6 else "Your guard is thin; strength nearly gone."
    return effectiveness, note


def user_heal(state):
    if state["heals_left"] <= 0:
        return "Heal failed—no med-gel left."
    amount = random.randint(16, 24)
    state["heals_left"] -= 1
    state["user_stamina"] = clamp(state["user_stamina"] - 8, 0, USER_MAX_STAMINA)
    state["user_hp"] = clamp(state["user_hp"] + amount, 0, USER_MAX_HP)
    return f"Med-gel floods your wounds; light seals the tear (+{amount} HP)."


def gothon_turn(state):
    if state["gothon_hp"] <= 0:
        return "", 0

    action = "attack" if random.random() < 0.65 else "dodge"

    if action == "dodge":
        return (
            "The Gothon twists space, its silhouette a red blur—your timing tightens as it evades.",
            0,
        )

    # attack
    base = random.randint(10, 18)
    damage = base
    narrative = f"The Gothon lunges with ion claws, metal screaming around you (-{damage} HP)."
    return narrative, damage


def apply_damage_to_user(state, incoming_damage):
    if incoming_damage <= 0:
        return 0, ""
    if state.get("defending"):
        stamina = state["user_stamina"]
        reduction = 0.6 if stamina >= 18 else 0.35
        blocked = int(incoming_damage * reduction)
        taken = max(0, incoming_damage - blocked)
        state["user_hp"] = clamp(state["user_hp"] - taken, 0, USER_MAX_HP)
        return taken, f"Shield absorbs {blocked} damage; the rest punches through (-{taken} HP)."
    state["user_hp"] = clamp(state["user_hp"] - incoming_damage, 0, USER_MAX_HP)
    return incoming_damage, f"The full strike connects (-{incoming_damage} HP)."


def take_turn(state, action):
    state["defending"] = False
    log_parts = []

    # User action
    if action == "attack":
        log_parts.append(user_attack(state))
    elif action == "defend":
        eff, note = user_defend(state)
        log_parts.append(note)
    elif action == "heal":
        log_parts.append(user_heal(state))
    else:
        log_parts.append("Unknown action; hesitation stalls you.")

    # Check win before Gothon acts
    if state["gothon_hp"] <= 0:
        return state, " ".join(log_parts), "victory"

    # Gothon turn
    gothon_text, raw_damage = gothon_turn(state)
    if gothon_text:
        log_parts.append(gothon_text)

    taken, defend_text = apply_damage_to_user(state, raw_damage)
    if defend_text:
        log_parts.append(defend_text)

    # Danger flair
    if state["user_hp"] <= DANGER_THRESHOLD:
        log_parts.append("⚠️ DANGER! Breath ragged, vision blurs—you are about to fall.")

    state["round"] += 1
    outcome = "defeat" if state["user_hp"] <= 0 else "ongoing"
    return state, " ".join(log_parts), outcome
