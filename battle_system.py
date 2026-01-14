# Battle System Module
# Contains all battle-related functions for card evaluation, damage calculation, and battle execution

import random
import math
import time
from translations import get_text
from PetSpirit import PetSpirit, Card


def create_water_pet():
    """Factory for the harbor water pet with its bespoke card kit."""
    pet = PetSpirit("Droplet", "Water", level=1, health=110, ad=8, shield=15, defense_power=8)
    pet.add_card("attack", Card("Tide Jab", "attack", 0, "A quick splash that uses the pet's ATK."))
    pet.add_card(
        "defense",
        Card(
            "Water Shielding",
            "defense",
            16,
            "Wraps the pet in water, adding shield and a defense boost.",
            effect="defense_shield",
        ),
    )
    pet.add_card(
        "heal",
        Card(
            "Water Cleanse",
            "heal",
            10,
            "Cleanses negative effects and restores a bit of health.",
            effect="cleanse",
        ),
    )
    pet.add_card(
        "special",
        Card(
            "Water Healing",
            "special",
            24,
            "Heals itself greatly and nearby pets. Cooldown 3 turns.",
            effect="team_heal",
        ),
    )
    return pet


def ensure_cooldowns(pet):
    """Ensure a pet has a cooldowns dictionary."""
    if not hasattr(pet, "cooldowns"):
        pet.cooldowns = {}


def ensure_shield_regen(pet):
    """Ensure a pet has a shield regen counter."""
    if not hasattr(pet, "_shield_regen_counter"):
        pet._shield_regen_counter = 0


def reset_shield_regen(pet):
    """Reset shield regen counter to 0."""
    ensure_shield_regen(pet)
    pet._shield_regen_counter = 0


def tick_shield_regen(pet):
    """Tick shield regeneration - recovers baseline shield every 4 rounds."""
    ensure_shield_regen(pet)
    if pet.max_shield <= 0:
        pet._shield_regen_counter = 0
        return
    if pet.shield >= pet.max_shield:
        pet._shield_regen_counter = 0
        return
    pet._shield_regen_counter += 1
    # Regenerate baseline shield every 4 rounds
    if pet._shield_regen_counter >= 4:
        # Ensure at least baseline max_shield; keep any overshield if present
        pet.shield = max(pet.shield, pet.max_shield)
        pet._shield_regen_counter = 0


def get_cooldown(pet, card):
    """Get current cooldown for a card."""
    if not card:
        return 0
    ensure_cooldowns(pet)
    return pet.cooldowns.get(card.name, 0)


def set_cooldown(pet, card, turns):
    """Set cooldown for a card."""
    if not card:
        return
    ensure_cooldowns(pet)
    pet.cooldowns[card.name] = max(0, int(turns))


def tick_cooldowns(pet):
    """Decrease all active cooldowns by 1."""
    ensure_cooldowns(pet)
    for k, v in list(pet.cooldowns.items()):
        if v > 0:
            pet.cooldowns[k] = v - 1


def evaluate_card_choice(player_pet, enemy_pet, card):
    """Evaluate how good a card choice is using minimax-like scoring.
    
    Scores actions based on:
    - Damage dealt (favored heavily)
    - Healing needs
    - Shield gaps
    - Health differential
    """
    action = card.card_type
    effect = getattr(card, "effect", None)
    score = 0
    
    if action == "attack":
        # Damage is valuable; scale by enemy attack stat
        damage = enemy_pet.attack_damage
        score += damage * 2.0
        # Bonus if player is high health (catch them before they heal)
        if player_pet.health > player_pet.max_health * 0.7:
            score += 10
    
    elif action == "special":
        if effect == "team_heal":
            heal_amount = card.power + int(enemy_pet.max_health * 0.05) + max(0, enemy_pet.level // 3)
            missing = player_pet.max_health - player_pet.health
            score += min(heal_amount, missing) * 2.0
            if player_pet.health < player_pet.max_health * 0.3:
                score += 15
        elif effect == "cleanse":
            heal_amount = card.power + int(enemy_pet.max_health * 0.04) + max(0, enemy_pet.level // 3)
            missing = player_pet.max_health - player_pet.health
            score += min(heal_amount, missing) * 1.5
            # Small bonus for cleanse utility
            score += 10
        else:
            # Special damage (true damage) scales with card power
            damage = card.power
            score += damage * 3.5
            # Extra bonus if player is below 50% health
            if player_pet.health < player_pet.max_health * 0.5:
                score += 20
    
    elif action == "heal":
        # Only heal if needed; penalize waste
        health_deficit = enemy_pet.max_health - enemy_pet.health
        if health_deficit > 0:
            if effect == "cleanse":
                heal_amount = card.power + int(enemy_pet.max_health * 0.04) + max(0, enemy_pet.level // 3)
            else:
                heal_amount = card.power + int(enemy_pet.max_health * 0.08) + max(0, enemy_pet.level // 2)
            actual_heal = min(heal_amount, health_deficit)
            score += actual_heal * 2.0
            # Critical heal if very low
            if enemy_pet.health < enemy_pet.max_health * 0.3:
                score += 25
        else:
            score -= 20  # Penalize healing at full health
    
    elif action == "defense":
        # Shield is valuable only if gap exists
        shield_deficit = enemy_pet.max_shield - enemy_pet.shield
        if shield_deficit > 0:
            shield_gain = card.power
            actual_shield = min(shield_gain, shield_deficit)
            score += actual_shield * 1.5
        else:
            score -= 10  # Penalize defending at max shield
    
    return score


def choose_enemy_card(player_pet, enemy_pet):
    """Use minimax strategy to choose the best card for the enemy."""
    cards = enemy_pet.get_available_cards()
    if not cards:
        return None
    
    best_card = None
    best_score = float('-inf')
    
    for card in cards:
        # Special handling for poison_no_cd - never skip it due to cooldown
        effect = getattr(card, "effect", None)
        if card.card_type == "special" and effect != "poison_no_cd" and get_cooldown(enemy_pet, card) > 0:
            continue  # skip specials on cooldown (except poison which has no CD)
        score = evaluate_card_choice(player_pet, enemy_pet, card)
        if score > best_score:
            best_score = score
            best_card = card
    
    return best_card if best_card else random.choice(cards)


def apply_card_effect(attacker, defender, card, allies=None):
    """Apply a card's effect in battle.
    
    Handles damage calculation, healing, shield gain, status effects.
    Returns a message describing what happened.
    """
    allies = allies or []
    action = card.card_type if card else "attack"
    effect = getattr(card, "effect", None) if card else None
    name = card.name if card else "Basic Attack"

    # Custom effects for defensive/special actions
    # Poison that stacks and has no cooldown; deals true damage each turn in run_battle
    if effect == "poison_no_cd":
        if not hasattr(defender, 'poison_stacks'):
            defender.poison_stacks = 0
            defender.poison_damage_per_stack = 0
        defender.poison_stacks += 1
        # Per-stack damage scales with ATTACKER's attack damage (not card power)
        # card.power is the base, attacker.attack_damage adds scaling
        per_stack = card.power + max(0, attacker.attack_damage // 5)
        # Keep the highest per-stack damage seen so later stacks are not weaker
        defender.poison_damage_per_stack = max(defender.poison_damage_per_stack, per_stack)
        total = defender.poison_stacks * defender.poison_damage_per_stack
        # IMPORTANT: Do NOT set cooldown for poison_no_cd - it has no cooldown
        return f"{attacker.name} uses {name}! {defender.name} is poisoned ({defender.poison_stacks} stacks, {total} dmg/turn)."
    
    # Earth defense - adds extra shield and temporary defense bonus with diminishing returns
    if effect == "earth_defense":
        gain = card.power if card else 0
        if attacker.max_shield == 0:
            attacker.max_shield = gain
        cap = attacker.max_shield or gain
        old_shield = attacker.shield
        attacker.shield = min(cap, attacker.shield + gain)
        shield_gained = attacker.shield - old_shield
        # Add temporary defense bonus with diminishing returns
        current_def = getattr(attacker, 'defense_power', 0)
        bonus_def = max(1, 10 - (current_def // 10))  # Diminishing returns: cap at ~50%
        attacker.defense_power = min(50, attacker.defense_power + bonus_def)
        return f"{attacker.name} uses {name}! +{shield_gained} shield and +{bonus_def}% defense!"
    
    # Fortify - increases shield and defense significantly with diminishing returns
    if effect == "fortify":
        shield_gain = card.power if card else 0
        if attacker.max_shield == 0:
            attacker.max_shield = shield_gain
        cap = attacker.max_shield or shield_gain
        old_shield = attacker.shield
        attacker.shield = min(cap, attacker.shield + shield_gain)
        shield_gained = attacker.shield - old_shield
        # Increase defense with diminishing returns (cap at 50%)
        current_def = getattr(attacker, 'defense_power', 0)
        def_boost = max(1, 15 - (current_def // 8))  # More generous but still diminishing
        attacker.defense_power = min(50, attacker.defense_power + def_boost)
        set_cooldown(attacker, card, 3)
        return f"{attacker.name} uses {name}! Fortified with +{shield_gained} shield and +{def_boost}% defense!"
    
    if effect == "team_heal":
        heal_amount = (card.power if card else 0) + int(attacker.max_health * 0.05) + max(0, attacker.level // 3)
        attacker.heal(heal_amount)
        ally_count = 0
        for ally in allies:
            if hasattr(ally, "heal"):
                ally.heal(max(1, heal_amount // 2))
                ally_count += 1
        set_cooldown(attacker, card, 3)
        return f"{attacker.name} uses {name}, healing {heal_amount} HP and restoring {ally_count} ally pets."

    if effect == "defense_shield":
        gain = card.power if card else 0
        if attacker.max_shield == 0:
            attacker.max_shield = gain
        cap = attacker.max_shield or gain
        attacker.shield = min(cap, attacker.shield + gain)
        # Defense bonus with diminishing returns (cap at 50%)
        current_def = getattr(attacker, 'defense_power', 0)
        bonus_def = max(1, max(3, gain // 3) - (current_def // 15))
        attacker.defense_power = min(50, attacker.defense_power + bonus_def)
        return f"{attacker.name} raises a water barrier (+{gain} shield, +{bonus_def}% defense)."

    if effect == "cleanse":
        removed = 0
        if hasattr(attacker, 'temporary_buffs'):
            negatives = {k: v for k, v in attacker.temporary_buffs.items() if v < 0}
            for stat, power in negatives.items():
                setattr(attacker, stat, getattr(attacker, stat, 0) - power)
            attacker.temporary_buffs = {k: v for k, v in attacker.temporary_buffs.items() if v >= 0}
            removed += len(negatives)
        if hasattr(attacker, 'status_effects'):
            removed += len(getattr(attacker, 'status_effects', []))
            attacker.status_effects = []
        # Also remove poison stacks from the user
        if hasattr(attacker, 'poison_stacks') and attacker.poison_stacks > 0:
            attacker.poison_stacks = 0
            attacker.poison_damage_per_stack = 0
        heal_amount = (getattr(card, "power", 0) if card else 0) + int(attacker.max_health * 0.04) + max(0, attacker.level // 3)
        if heal_amount:
            attacker.heal(heal_amount)
        reset_shield_regen(attacker)
        heal_text = f" and heals {heal_amount} HP" if heal_amount else ""
        return f"{attacker.name} uses {name} and cleanses all negative effects{heal_text}."

    # Standard actions
    if action == "attack":
        # Scale attack by pet level for modest growth
        base_damage = attacker.attack_damage if card else 3
        base_damage += max(0, attacker.level // 2)
        defense_pct = max(0, min(100, getattr(defender, "defense_power", 0)))
        reduced = base_damage * (1 - defense_pct / 100)
        reduced_int = max(0, math.floor(reduced))
        blocked = min(defender.shield, reduced_int)
        if blocked:
            defender.shield -= blocked
        net_damage = max(0, reduced_int - blocked)
        defender.take_damage(net_damage)
        reset_shield_regen(defender)
        return f"{attacker.name} uses {name} for {net_damage} damage (blocked {blocked})."
    
    if action == "special":
        eff = getattr(card, "effect", None)
        true_damage = 0  # Initialize for return statement
        if eff in ("team_heal", "cleanse", "defense_shield", "shield_regrow", "earth_defense", "fortify"):
            # Non-damage specials handled above in custom effects
            pass
        else:
            # Damage special scales slightly with attack
            base_damage = (card.power if card else 10) + max(0, attacker.attack_damage // 4)
            true_damage = max(0, math.floor(base_damage))
            defender.take_damage(true_damage)
        set_cooldown(attacker, card, 3)
        reset_shield_regen(defender)
        if getattr(card, "effect", None) in ("team_heal", "cleanse", "defense_shield", "shield_regrow", "earth_defense", "fortify"):
            return f"{attacker.name} uses {name}!"
        return f"{attacker.name} uses {name} for {true_damage} true damage (ignores shield)!"
    
    if action == "defense":
        # Scale shield gain modestly by defense power
        gain = (card.power if card else 0) + max(0, attacker.defense_power // 5)
        if attacker.max_shield == 0:
            attacker.max_shield = gain
        cap = attacker.max_shield or gain
        attacker.shield = min(cap, attacker.shield + gain)
        return f"{attacker.name} braces and gains {gain} shield."
    
    if action == "heal":
        # Scale healing by max health and level
        amount = (card.power if card else 5) + int(attacker.max_health * 0.08) + max(0, attacker.level // 2)
        attacker.heal(amount)
        return f"{attacker.name} heals {amount} HP."
    
    return f"{attacker.name} hesitates."
