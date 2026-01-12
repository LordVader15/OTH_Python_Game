# Copyright (c) 2025 Marlon Fehr
import os
import random
import threading
import time
import sys
import json
import math
from collections import deque
from NPC import NPC
from translations import Translations, get_text
from Home import Home, Basement, City, UTF8, PLAYER_CHAR
from Rooms import FireStationRoom, HospitalRoom, LibraryRoom, MarketRoom, CityHallRoom, Dungeon
from Player import Player
from Items import Item, generate_random_item, clear_temporary_buffs, _get_base_power_for_stat, _generate_permanent_item_name


COLOR_RESET = "\x1b[0m"
COLOR_MAP = {
    PLAYER_CHAR: '\x1b[94m◉\x1b[0m',  # bright blue player marker
    '♣': '\x1b[92m♣\x1b[0m',  # green trees
    '🞥': '\x1b[92m🞥\x1b[0m',  # green hospital marker
    'E': '\x1b[91mE\x1b[0m',  # red enemy marker
    'N': 'N',  # default NPC marker (blink handled dynamically)
    'M': 'M',  # Mother NPC marker
}

def _set_battle_mode(world_state, enabled):
    world_state["in_battle"] = enabled


def _clear_console():
    os.system('cls' if os.name == 'nt' else 'clear')


def _add_item_to_inventory(player, item):
    """Add an item to the first available empty slot in the player's inventory."""
    # First, compact inventory by removing "Empty" strings
    player._item_inventory = [i for i in player._item_inventory if isinstance(i, Item)]
    # Then append the new item
    player._item_inventory.append(item)
    return True


def _format_pet_status(pet):
    return (
        f"{pet.name} HP {pet.health}/{pet.max_health} | SH {pet.shield}/{pet.max_shield} "
        f"| DEF {getattr(pet, 'defense_power', 0)}% | Lv {pet.level}"
    )


def _format_pet_details(pet):
    """Return a multi-line detail string for a pet."""
    lines = []
    lines.append("=" * 60)
    lines.append(f"Name   : {pet.name}")
    lines.append(f"Element: {pet.element}")
    lines.append(f"Level  : {pet.level}")
    lines.append(f"Health : {pet.health}/{pet.max_health}")
    lines.append(f"Shield : {pet.shield}/{pet.max_shield}")
    lines.append(f"Attack : {pet.attack_damage}")
    lines.append(f"Defense: {pet.defense_power}%")
    lines.append("=" * 60)
    lines.append("Cards:")
    for card in pet.get_available_cards():
        effect_note = f" ({card.effect})" if getattr(card, "effect", None) else ""
        lines.append(f"  - {card.name} [{card.card_type}{effect_note}] PWR:{card.power} :: {card.description}")
    if not pet.get_available_cards():
        lines.append("  (No cards equipped)")
    lines.append("=" * 60)
    return "\n".join(lines)


def _render_cards(pet):
    cards = pet.get_available_cards()
    if not cards:
        return []
    if not hasattr(pet, "cooldowns"):
        pet.cooldowns = {}
    width = max(len(card.name) for card in cards) + 20
    lines = []
    border = "┌" + "─" * width + "┐"
    lines.append(border)
    grey = "\x1b[90m"
    reset = "\x1b[0m"
    for idx, card in enumerate(cards, 1):
        cd = pet.cooldowns.get(card.name, 0)
        cd_text = f" (CD:{cd})" if cd > 0 else ""
        title = f"{idx}. {card.name} [{card.card_type}]{cd_text}"
        title_disp = f"{grey}{title}{reset}" if cd > 0 else title
        # Calculate actual damage/effect for display
        effect = getattr(card, "effect", None)
        if card.card_type == "attack":
            actual_power = pet.attack_damage
            power_str = f"DMG:{actual_power}"
        elif card.card_type == "special":
            if effect == "team_heal":
                power_str = f"HEAL:{card.power} (team)"
            else:
                actual_power = card.power
                power_str = f"TRUE_DMG:{actual_power}"
        elif card.card_type == "defense":
            if effect == "defense_shield":
                bonus_def = max(3, card.power // 3)
                power_str = f"SHIELD:+{card.power} DEF:+{bonus_def}%"
            else:
                actual_power = card.power
                power_str = f"SHIELD:+{actual_power}"
        elif card.card_type == "heal":
            if effect == "cleanse":
                power_str = "Cleanse"
            else:
                power_str = f"HEAL:+{card.power}"
        else:
            power_str = f"P{card.power}"
        content = f"{title_disp} {power_str}"
        lines.append("│" + content.ljust(width) + "│")
        lines.append("│" + card.description[:width].ljust(width) + "│")
        if idx != len(cards):
            lines.append("├" + "─" * width + "┤")
    lines.append("└" + "─" * width + "┘")
    return lines


def _create_water_pet():
    """Factory for the harbor water pet with its bespoke card kit."""
    from PetSpirit import PetSpirit, Card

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


def _animate_action(text, delay=0.02):
    bar = "[" + " " * 20 + "]"
    sys.stdout.write(text + "\n")
    sys.stdout.flush()
    sys.stdout.write(bar + "\r")
    sys.stdout.flush()
    for i in range(1, 21):
        filled = "#" * i + " " * (20 - i)
        sys.stdout.write("[" + filled + "]\r")
        sys.stdout.flush()
        time.sleep(delay)
    sys.stdout.write("\n")
    sys.stdout.flush()


def _ensure_cooldowns(pet):
    if not hasattr(pet, "cooldowns"):
        pet.cooldowns = {}


def _ensure_shield_regen(pet):
    if not hasattr(pet, "_shield_regen_counter"):
        pet._shield_regen_counter = 0


def _reset_shield_regen(pet):
    _ensure_shield_regen(pet)
    pet._shield_regen_counter = 0


def _tick_shield_regen(pet):
    _ensure_shield_regen(pet)
    if pet.max_shield <= 0:
        pet._shield_regen_counter = 0
        return
    if pet.shield >= pet.max_shield:
        pet._shield_regen_counter = 0
        return
    pet._shield_regen_counter += 1
    if pet._shield_regen_counter >= 2:
        pet.shield = pet.max_shield
        pet._shield_regen_counter = 0


def _get_cooldown(pet, card):
    if not card:
        return 0
    _ensure_cooldowns(pet)
    return pet.cooldowns.get(card.name, 0)


def _set_cooldown(pet, card, turns):
    if not card:
        return
    _ensure_cooldowns(pet)
    pet.cooldowns[card.name] = max(0, int(turns))


def _tick_cooldowns(pet):
    _ensure_cooldowns(pet)
    for k, v in list(pet.cooldowns.items()):
        if v > 0:
            pet.cooldowns[k] = v - 1


def _prompt_player_card(pet, enemy_pet=None):
    """Interactive card selection with damage preview for hovered card.

    Arrow keys or WASD to navigate, Enter to select.
    """
    import msvcrt

    def _predict_enemy_after(attacker, defender, card):
        if not defender or not card:
            return None
        if card.card_type == "attack":
            base = attacker.attack_damage
            defense_pct = max(0, min(100, getattr(defender, "defense_power", 0)))
            reduced = base * (1 - defense_pct / 100)
            reduced_int = max(0, math.floor(reduced))
        elif card.card_type == "special":
            base = card.power
            reduced_int = max(0, math.floor(base))
        else:
            return None
        if card.card_type == "special":
            # true damage ignores shield
            blocked = 0
            net = reduced_int
        else:
            blocked = min(defender.shield, reduced_int)
            net = max(0, reduced_int - blocked)
        remain = max(0, defender.health - net)
        return remain, net, blocked

    cards = pet.get_available_cards()
    if not cards:
        return None

    cursor = 0

    def draw_card_menu():
        _clear_console()
        print(get_text('battle', 'select_card'))
        print("=" * 50)
        print(_format_pet_status(pet))
        if enemy_pet:
            print(_format_pet_status(enemy_pet))
        print()

        for idx, card in enumerate(cards, 1):
            marker = "▶" if idx - 1 == cursor else " "
            cd = _get_cooldown(pet, card)
            cd_text = f" (CD:{cd})" if cd > 0 else ""
            title = f"{marker} {idx}. {card.name} [{card.card_type}]{cd_text}"
            if cd > 0:
                title = "\x1b[90m" + title + "\x1b[0m"
            print(title)
            if card.card_type == "attack":
                print(f"    DMG: {pet.attack_damage}")
            elif card.card_type == "special":
                print(f"    TRUE_DMG: {card.power}")
            elif card.card_type == "defense":
                print(f"    SHIELD: +{max(pet.defense_power, card.power)}")
            elif card.card_type == "heal":
                print(f"    {get_text('battle', 'heal')}: +{card.power}")
            print(f"    {card.description}")

            if idx - 1 == cursor and enemy_pet and card.card_type in ("attack", "special"):
                remain, dmg, blocked = _predict_enemy_after(pet, enemy_pet, card)
                if card.card_type == "special":
                    print("    " + get_text('battle', 'after_use_true').format(remain, enemy_pet.max_health, dmg))
                else:
                    print("    " + get_text('battle', 'after_use_normal').format(remain, enemy_pet.max_health, dmg, blocked))
            if idx - 1 == cursor and cd > 0:
                print("    " + get_text('battle', 'on_cooldown').format(cd))

    draw_card_menu()

    while True:
        if msvcrt.kbhit():
            ch = msvcrt.getwch()
            if ch in ('\x00', '\xe0'):
                code = msvcrt.getwch()
                if code == 'H':
                    cursor = max(0, cursor - 1)
                    draw_card_menu()
                elif code == 'P':
                    cursor = min(len(cards) - 1, cursor + 1)
                    draw_card_menu()
            elif ch.lower() in ('w', 'a', 's', 'd'):
                if ch.lower() == 'w':
                    cursor = max(0, cursor - 1)
                    draw_card_menu()
                elif ch.lower() == 's':
                    cursor = min(len(cards) - 1, cursor + 1)
                    draw_card_menu()
                elif ch.lower() == 'a':
                    cursor = 0
                    draw_card_menu()
                elif ch.lower() == 'd':
                    cursor = len(cards) - 1
                    draw_card_menu()
            elif ch == '\r':
                chosen = cards[cursor]
                cd = _get_cooldown(pet, chosen)
                if chosen.card_type == "special" and cd > 0:
                    _clear_console()
                    print("=" * 60)
                    print(get_text('battle', 'card_on_cooldown').format(chosen.name, cd))
                    print("=" * 60)
                    print("\n" + get_text('ui', 'press_any_key'))
                    while not msvcrt.kbhit():
                        time.sleep(0.02)
                    msvcrt.getwch()
                    draw_card_menu()
                    continue
                return chosen
        time.sleep(0.05)


def _evaluate_card_choice(player_pet, enemy_pet, card):
    """Evaluate how good a card choice is using minimax-like scoring.
    
    Scores actions based on:
    - Damage dealt (favored heavily)
    - Healing needs
    - Shield gaps
    - Health differential
    """
    action = card.card_type
    score = 0
    
    if action == "attack":
        # Damage is valuable; scale by enemy attack stat
        damage = enemy_pet.attack_damage
        score += damage * 2.0
        # Bonus if player is high health (catch them before they heal)
        if player_pet.health > player_pet.max_health * 0.7:
            score += 10
    
    elif action == "special":
        # Special cards deal high true damage and are strongest option
        damage = card.power
        score += damage * 3.5
        # Extra bonus if player is below 50% health
        if player_pet.health < player_pet.max_health * 0.5:
            score += 20
    
    elif action == "heal":
        # Only heal if needed; penalize waste
        health_deficit = enemy_pet.max_health - enemy_pet.health
        if health_deficit > 0:
            heal_amount = card.power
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


def _choose_enemy_card(player_pet, enemy_pet):
    """Use minimax strategy to choose the best card for the enemy."""
    cards = enemy_pet.get_available_cards()
    if not cards:
        return None
    
    best_card = None
    best_score = float('-inf')
    
    for card in cards:
        # Special handling for poison_no_cd - never skip it due to cooldown
        effect = getattr(card, "effect", None)
        if card.card_type == "special" and effect != "poison_no_cd" and _get_cooldown(enemy_pet, card) > 0:
            continue  # skip specials on cooldown (except poison which has no CD)
        score = _evaluate_card_choice(player_pet, enemy_pet, card)
        if score > best_score:
            best_score = score
            best_card = card
    
    return best_card if best_card else random.choice(cards)


def _apply_card_effect(attacker, defender, card, allies=None):
    allies = allies or []
    action = card.card_type if card else "attack"
    effect = getattr(card, "effect", None) if card else None
    name = card.name if card else "Basic Attack"

    # Custom effects first
    # Special poison effect - no cooldown, stacks, true damage
    if effect == "poison_no_cd":
        poison_dmg = card.power if card else 0
        # Initialize poison stacks if not present
        if not hasattr(defender, 'poison_stacks'):
            defender.poison_stacks = 0
        if not hasattr(defender, 'poison_damage_per_stack'):
            defender.poison_damage_per_stack = 0
        
        # Add a poison stack
        defender.poison_stacks += 1
        defender.poison_damage_per_stack = poison_dmg
        
        return f"{attacker.name} uses {name}! Applied {poison_dmg} poison (Stack {defender.poison_stacks}). This will deal {poison_dmg * defender.poison_stacks} true damage each turn!"
    
    # Shield regrow effect - instantly restores shield to max
    if effect == "shield_regrow":
        old_shield = attacker.shield
        attacker.shield = attacker.max_shield
        gained = attacker.shield - old_shield
        return f"{attacker.name} uses {name}! Shield instantly restored from {old_shield} to {attacker.shield} (+{gained})!"
    
    # Earth defense - adds extra shield and temporary defense bonus
    if effect == "earth_defense":
        gain = card.power if card else 0
        if attacker.max_shield == 0:
            attacker.max_shield = gain
        cap = attacker.max_shield or gain
        old_shield = attacker.shield
        attacker.shield = min(cap, attacker.shield + gain)
        shield_gained = attacker.shield - old_shield
        # Add temporary defense bonus
        bonus_def = 10
        attacker.defense_power += bonus_def
        return f"{attacker.name} uses {name}! +{shield_gained} shield and +{bonus_def}% defense!"
    
    # Fortify - increases shield and defense significantly
    if effect == "fortify":
        shield_gain = card.power if card else 0
        if attacker.max_shield == 0:
            attacker.max_shield = shield_gain
        cap = attacker.max_shield or shield_gain
        old_shield = attacker.shield
        attacker.shield = min(cap, attacker.shield + shield_gain)
        shield_gained = attacker.shield - old_shield
        # Increase defense by 15%
        def_boost = 15
        attacker.defense_power += def_boost
        _set_cooldown(attacker, card, 3)
        return f"{attacker.name} uses {name}! Fortified with +{shield_gained} shield and +{def_boost}% defense!"
    
    if effect == "team_heal":
        heal_amount = card.power if card else 0
        attacker.heal(heal_amount)
        ally_count = 0
        for ally in allies:
            if hasattr(ally, "heal"):
                ally.heal(max(1, heal_amount // 2))
                ally_count += 1
        _set_cooldown(attacker, card, 3)
        return f"{attacker.name} uses {name}, healing {heal_amount} HP and restoring {ally_count} ally pets."

    if effect == "defense_shield":
        gain = card.power if card else 0
        if attacker.max_shield == 0:
            attacker.max_shield = gain
        cap = attacker.max_shield or gain
        attacker.shield = min(cap, attacker.shield + gain)
        bonus_def = max(3, gain // 3)
        attacker.defense_power += bonus_def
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
        heal_amount = max(0, getattr(card, "power", 0)) if card else 0
        if heal_amount:
            attacker.heal(heal_amount)
        _reset_shield_regen(attacker)
        heal_text = f" and heals {heal_amount} HP" if heal_amount else ""
        return f"{attacker.name} uses {name} and cleanses all negative effects{heal_text}."

    # Standard actions
    if action == "attack":
        base_damage = attacker.attack_damage if card else 3
        defense_pct = max(0, min(100, getattr(defender, "defense_power", 0)))
        reduced = base_damage * (1 - defense_pct / 100)
        reduced_int = max(0, math.floor(reduced))
        blocked = min(defender.shield, reduced_int)
        if blocked:
            defender.shield -= blocked
        net_damage = max(0, reduced_int - blocked)
        defender.take_damage(net_damage)
        _reset_shield_regen(defender)
        return f"{attacker.name} uses {name} for {net_damage} damage (blocked {blocked})."
    if action == "special":
        base_damage = card.power if card else 10
        true_damage = max(0, math.floor(base_damage))
        defender.take_damage(true_damage)
        _set_cooldown(attacker, card, 3)
        _reset_shield_regen(defender)
        return f"{attacker.name} uses {name} for {true_damage} true damage (ignores shield)!"
    if action == "defense":
        gain = card.power if card else 0
        if attacker.max_shield == 0:
            attacker.max_shield = gain
        cap = attacker.max_shield or gain
        attacker.shield = min(cap, attacker.shield + gain)
        return f"{attacker.name} braces and gains {gain} shield."
    if action == "heal":
        amount = card.power if card else 5
        attacker.heal(amount)
        return f"{attacker.name} heals {amount} HP."
    return f"{attacker.name} hesitates."


def _run_battle(player_pet, enemy_pet, world_state=None, player_allies=None, enemy_allies=None):
    player_pet.shield = min(player_pet.shield, player_pet.max_shield)
    enemy_pet.shield = min(enemy_pet.shield, enemy_pet.max_shield)
    _ensure_cooldowns(player_pet)
    _ensure_cooldowns(enemy_pet)
    _ensure_shield_regen(player_pet)
    _ensure_shield_regen(enemy_pet)
    
    # Initialize poison tracking
    if not hasattr(player_pet, 'poison_stacks'):
        player_pet.poison_stacks = 0
        player_pet.poison_damage_per_stack = 0
    if not hasattr(enemy_pet, 'poison_stacks'):
        enemy_pet.poison_stacks = 0
        enemy_pet.poison_damage_per_stack = 0

    player_allies = player_allies or []
    enemy_allies = enemy_allies or []
    player_base_def = player_pet.defense_power
    enemy_base_def = enemy_pet.defense_power

    while player_pet.is_alive() and enemy_pet.is_alive():
        _tick_cooldowns(player_pet)
        _tick_cooldowns(enemy_pet)
        _tick_shield_regen(player_pet)
        _tick_shield_regen(enemy_pet)
        
        # Apply poison damage at the start of each turn (true damage)
        poison_messages = []
        if player_pet.poison_stacks > 0:
            poison_total = player_pet.poison_stacks * player_pet.poison_damage_per_stack
            player_pet.take_damage(poison_total)
            poison_messages.append(get_text('battle', 'poison_damage').format(player_pet.name, poison_total, player_pet.poison_stacks))
        if enemy_pet.poison_stacks > 0:
            poison_total = enemy_pet.poison_stacks * enemy_pet.poison_damage_per_stack
            enemy_pet.take_damage(poison_total)
            poison_messages.append(get_text('battle', 'poison_damage').format(enemy_pet.name, poison_total, enemy_pet.poison_stacks))
        
        _clear_console()
        print(get_text('battle', 'title'))
        print("=" * 40)
        print(_format_pet_status(player_pet))
        if player_pet.poison_stacks > 0:
            print("  " + get_text('battle', 'poisoned').format(player_pet.poison_stacks, player_pet.poison_stacks * player_pet.poison_damage_per_stack))
        print(_format_pet_status(enemy_pet))
        if enemy_pet.poison_stacks > 0:
            print("  " + get_text('battle', 'poisoned').format(enemy_pet.poison_stacks, enemy_pet.poison_stacks * enemy_pet.poison_damage_per_stack))
        print()
        
        # Display poison damage messages
        for msg in poison_messages:
            print(msg)
        if poison_messages:
            print()
        for line in _render_cards(player_pet):
            print(line)
        print(get_text('battle', 'press_enter_attack'))

        player_card = _prompt_player_card(player_pet, enemy_pet)
        summary = _apply_card_effect(player_pet, enemy_pet, player_card, allies=player_allies)
        _animate_action(summary)
        if not enemy_pet.is_alive():
            break

        time.sleep(0.4)
        enemy_card = _choose_enemy_card(player_pet, enemy_pet)
        enemy_name = enemy_card.name if enemy_card else "Basic Attack"
        _animate_action(f"{enemy_pet.name} prepares {enemy_name}...")
        enemy_summary = _apply_card_effect(enemy_pet, player_pet, enemy_card, allies=enemy_allies)
        _animate_action(enemy_summary)
        if not player_pet.is_alive():
            # Clear temporary buffs when pet is defeated
            clear_temporary_buffs(player_pet)
            break

        input("Press Enter to continue the fight...")

    # Restore defense values in case temporary battle buffs were applied
    player_pet.defense_power = player_base_def
    enemy_pet.defense_power = enemy_base_def
    
    # Clear poison stacks after battle
    player_pet.poison_stacks = 0
    player_pet.poison_damage_per_stack = 0
    enemy_pet.poison_stacks = 0
    enemy_pet.poison_damage_per_stack = 0

    return player_pet.is_alive()


def _handle_post_move_event(world_state, areas, player, player_pos, prev_pos, redraw_flag, render_lock):
    structure = world_state["structure"]
    if not isinstance(structure, Dungeon):
        return

    # Check if there's an enemy at the current position
    enemy = structure.get_enemy_at((player_pos[0], player_pos[1]))
    if not enemy:
        return

    active_pet = player.get_first_living_pet()
    if not active_pet:
        _clear_console()
        print(get_text('battle', 'need_pet'))
        time.sleep(1.2)
        with render_lock:
            structure.restore_cell(player_pos[0], player_pos[1])
            player_pos[0], player_pos[1] = prev_pos
            structure._structure[player_pos[0]][player_pos[1]] = PLAYER_CHAR
        redraw_flag[0] = True
        return

    # Allow player to select which pet to use before battle
    world_state["in_menu"] = True
    active_pet = _select_battle_pet(player, active_pet, world_state)
    world_state["in_menu"] = False

    _set_battle_mode(world_state, True)
    player_allies = [pet for pet in player.get_pets() if pet is not active_pet]
    battle_won = _run_battle(active_pet, enemy, world_state=world_state, player_allies=player_allies)
    if battle_won:
        structure.mark_enemy_defeated((player_pos[0], player_pos[1]))
        redraw_flag[0] = True
        _clear_console()
        print(get_text('battle', 'defeated').format(enemy.name, structure.enemies_remaining))
        
        # Increment quest progress if player has an active quest
        if player and hasattr(player, 'quest_system'):
            player.quest_system.increment_enemy_count()
            active_quest = player.quest_system.get_active_quest()
            if active_quest:
                print(f"Quest Progress: {active_quest.progress()}")
        
        # Check if this is the Nature Spirit boss and hasn't been captured yet
        is_nature_boss = "Nature Spirit (BOSS)" in enemy.name
        already_captured = world_state.get("nature_spirit_captured", False)
        
        if is_nature_boss and not already_captured:
            _clear_console()
            print("=" * 60)
            print(get_text('boss', 'nature_header'))
            print("=" * 60)
            print()
            print(get_text('boss', 'nature_recognize').format(enemy.name))
            print(get_text('boss', 'nature_bond'))
            print()
            print(get_text('boss', 'nature_joined'))
            print()
            print(f"  Name: {enemy.name}")
            print(f"  Element: {enemy.element}")
            print(f"  Level: {enemy.level}")
            print(f"  Max HP: {enemy.max_health}")
            print(f"  Max Shield: {enemy.max_shield}")
            print(f"  Attack: {enemy.attack_damage}")
            print()
            print(get_text('boss', 'nature_abilities'))
            print(get_text('boss', 'nature_ability_1'))
            print(get_text('boss', 'nature_ability_2'))
            print(get_text('boss', 'nature_ability_3'))
            print(get_text('boss', 'nature_ability_4'))
            print()
            print("=" * 60)
            
            # Create a fresh copy of the boss for the player (with full health)
            from PetSpirit import PetSpirit, Card
            captured_spirit = PetSpirit(
                "Nature Spirit",
                "Nature",
                level=5,
                health=70,
                ad=18,
                shield=28,
                defense_power=9
            )
            captured_spirit.shield = 28
            
            # Add all the special cards
            poison_damage = max(1, captured_spirit.attack_damage // 10)
            captured_spirit.add_card("special", Card(
                "Toxic Spores", 
                "special", 
                poison_damage, 
                f"Apply {poison_damage} poison (true dmg, stacks, lasts forever)",
                effect="poison_no_cd"
            ))
            captured_spirit.add_card("defense", Card(
                "Overgrowth", 
                "defense", 
                14, 
                "Summon thick vines to fortify shield"
            ))
            captured_spirit.add_card("heal", Card(
                "Regeneration", 
                "heal", 
                28, 
                "Nature's power instantly restores shield",
                effect="shield_regrow"
            ))
            captured_spirit.add_card("attack", Card(
                "Thorn Strike", 
                "attack", 
                0, 
                "Attack with sharp thorns"
            ))
            
            # Add to player's pet inventory
            player.add_pet(captured_spirit)
            world_state["nature_spirit_captured"] = True
            
            print("\n" + get_text('ui', 'press_any_key'))
            import msvcrt
            while not msvcrt.kbhit():
                time.sleep(0.02)
            msvcrt.getwch()
        
        # Check if this is the Earth Spirit boss and hasn't been captured yet
        is_earth_boss = "Earth Spirit (BOSS)" in enemy.name
        earth_already_captured = world_state.get("earth_spirit_captured", False)
        
        if is_earth_boss and not earth_already_captured:
            _clear_console()
            print("=" * 60)
            print(get_text('boss', 'earth_header'))
            print("=" * 60)
            print()
            print(get_text('boss', 'earth_acknowledge').format(enemy.name))
            print(get_text('boss', 'earth_pledge'))
            print()
            print(get_text('boss', 'earth_joined'))
            print()
            print(f"  Name: {enemy.name}")
            print(f"  Element: {enemy.element}")
            print(f"  Level: {enemy.level}")
            print(f"  Max HP: {enemy.max_health}")
            print(f"  Max Shield: {enemy.max_shield}")
            print(f"  Attack: {enemy.attack_damage}")
            print(f"  Defense: {enemy.defense_power}%")
            print()
            print(get_text('boss', 'earth_abilities'))
            print(get_text('boss', 'earth_ability_1'))
            print(get_text('boss', 'earth_ability_2'))
            print(get_text('boss', 'earth_ability_3'))
            print(get_text('boss', 'earth_ability_4'))
            print()
            print("=" * 60)
            
            # Create a fresh copy of the boss for the player (with full health)
            from PetSpirit import PetSpirit, Card
            captured_spirit = PetSpirit(
                "Earth Spirit",
                "Earth",
                level=10,
                health=180,
                ad=24,
                shield=38,
                defense_power=24
            )
            captured_spirit.shield = 38
            
            # Add all the special cards
            captured_spirit.add_card("attack", Card(
                "Boulder Smash", 
                "attack", 
                0, 
                "Crush enemies with a heavy stone"
            ))
            captured_spirit.add_card("defense", Card(
                "Stone Wall", 
                "defense", 
                34, 
                "Erect an impenetrable barrier of stone",
                effect="earth_defense"
            ))
            captured_spirit.add_card("heal", Card(
                "Earth's Blessing", 
                "heal", 
                50, 
                "Draw vitality from the earth itself"
            ))
            captured_spirit.add_card("special", Card(
                "Fortify", 
                "special", 
                20, 
                "Harden defenses, gaining shield and boosting defense by 15%",
                effect="fortify"
            ))
            
            # Add to player's pet inventory
            player.add_pet(captured_spirit)
            world_state["earth_spirit_captured"] = True
            
            print("\n" + get_text('ui', 'press_any_key'))
            import msvcrt
            while not msvcrt.kbhit():
                time.sleep(0.02)
            msvcrt.getwch()
            
            # Display ending story sequence
            _clear_console()
            print("=" * 60)
            print()
            for i in range(3):
                print(get_text('story', 'end', i))
                print()
                time.sleep(0.8)
            print("=" * 60)
            print("\n" + get_text('ui', 'press_any_key'))
            while not msvcrt.kbhit():
                time.sleep(0.02)
            msvcrt.getwch()
        
        # Check for item drop
        dungeon_floor = world_state.get('dungeon_floor', 1)
        dropped_item = generate_random_item(dungeon_floor)
        if dropped_item:
            _add_item_to_inventory(player, dropped_item)
            print("\n" + get_text('battle', 'item_dropped').format(enemy.name, dropped_item))
            print(f"   {dropped_item.description}")
        
        time.sleep(1.5)
    else:
        _clear_console()
        print(get_text('battle', 'pet_defeated').format(active_pet.name))
        time.sleep(1.0)
        
        # Show tutorial message on first defeat
        if not world_state.get("first_defeat_shown", False):
            _clear_console()
            print("=" * 50)
            print(get_text('ui', 'defeat_header'))
            print("=" * 50)
            print()
            print(get_text('ui', 'defeat_message'))
            print()
            print(get_text('ui', 'defeat_tip'))
            print(get_text('ui', 'defeat_tip2'))
            print(get_text('ui', 'defeat_tip3'))
            print()
            print("=" * 50)
            print("\n" + get_text('ui', 'press_any_key'))
            import msvcrt
            while not msvcrt.kbhit():
                time.sleep(0.02)
            msvcrt.getwch()
            world_state["first_defeat_shown"] = True
        
        with render_lock:
            structure.restore_cell(player_pos[0], player_pos[1])
            _perform_transition(
                world_state,
                areas,
                ("city", "city_dungeon_east"),
                player_pos,
                redraw_flag,
                player,
            )
    _set_battle_mode(world_state, False)


def _try_fishing_event(structure, player, world_state, player_pos):
    """Handle fishing at the city harbor. Returns True if an interaction occurred."""
    if world_state.get("name") != "city":
        return False
    harbor_spot = getattr(structure, "harbor_spot", None)
    if not harbor_spot:
        return False
    y, x = player_pos[0], player_pos[1]
    if abs(y - harbor_spot[0]) > 1 or abs(x - harbor_spot[1]) > 1:
        return False

    world_state["in_menu"] = True
    _clear_console()
    print("Harbor Fishing")
    print("=" * 40)
    if world_state.get("water_pet_caught"):
        print("You enjoy the calm waves. The water spirit you befriended still follows you.")
    else:
        print("You cast your line into the harbor...")
        time.sleep(0.8)
        print("A gentle glow rises from the water!")
        time.sleep(0.8)
        water_pet = _create_water_pet()
        player.add_pet(water_pet)
        world_state["water_pet_caught"] = True
        print(f"\nYou caught {water_pet.name}, a Water pet spirit!")
        print(_format_pet_details(water_pet))
    print("\nPress any key to continue...")
    import msvcrt
    while not msvcrt.kbhit():
        time.sleep(0.02)
    msvcrt.getwch()
    world_state["in_menu"] = False
    return True



def _open_hospital_healing_menu(player, world_state):
    """Hospital healing menu - select a pet to heal for free."""
    import msvcrt
    from PetSpirit import PetSpirit
    
    pets = [p for p in player.get_pets() if isinstance(p, PetSpirit)]
    if not pets:
        _clear_console()
        print(get_text('ui', 'hospital_header'))
        print("=" * 40)
        print(get_text('ui', 'hospital_no_pets'))
        print("\n" + get_text('ui', 'press_any_key'))
        while not msvcrt.kbhit():
            time.sleep(0.02)
        msvcrt.getwch()
        return
    
    cursor = 0
    
    def draw_menu():
        _clear_console()
        print(get_text('ui', 'hospital_select'))
        print("=" * 40)
        print(get_text('ui', 'hospital_free'))
        print()
        
        for idx, pet in enumerate(pets):
            marker = "▶" if idx == cursor else " "
            status = get_text('ui', 'hospital_full_hp') if pet.health >= pet.max_health else f"{pet.health}/{pet.max_health} HP"
            print(f"{marker} {idx + 1}. {pet.name} - {status}")
            if pet.health >= pet.max_health:
                print(f"     {get_text('ui', 'hospital_already_full')}")
            else:
                heal_amount = pet.max_health - pet.health
                print(f"     {get_text('ui', 'hospital_will_heal').format(heal_amount)}")
        
        print()
        print(get_text('ui', 'hospital_controls'))
    
    draw_menu()
    
    while True:
        if msvcrt.kbhit():
            ch = msvcrt.getwch()
            if ch in ('\x00', '\xe0'):
                code = msvcrt.getwch()
                if code == 'H':  # Up arrow
                    cursor = max(0, cursor - 1)
                    draw_menu()
                elif code == 'P':  # Down arrow
                    cursor = min(len(pets) - 1, cursor + 1)
                    draw_menu()
            elif ch.lower() in ('w', 's'):
                if ch.lower() == 'w':
                    cursor = max(0, cursor - 1)
                else:
                    cursor = min(len(pets) - 1, cursor + 1)
                draw_menu()
            elif ch == '\r':  # Enter
                selected_pet = pets[cursor]
                if selected_pet.health >= selected_pet.max_health:
                    _clear_console()
                    print(get_text('ui', 'hospital_pet_full').format(selected_pet.name))
                    time.sleep(1.0)
                    draw_menu()
                else:
                    old_health = selected_pet.health
                    selected_pet.health = selected_pet.max_health
                    selected_pet.shield = 0  # Reset shield
                    _clear_console()
                    print("\n" + get_text('ui', 'hospital_healed').format(selected_pet.name))
                    print(f"HP: {old_health} → {selected_pet.health}")
                    print("\n" + get_text('ui', 'press_any_key'))
                    while not msvcrt.kbhit():
                        time.sleep(0.02)
                    msvcrt.getwch()
                    return
            elif ch == '\x1b':  # ESC
                return
        time.sleep(0.05)


def _open_library_study_menu(player, world_state):
    """Library study desk: consume an item with a small study bonus for a chosen pet."""
    usable_items = [
        (idx, itm)
        for idx, itm in enumerate(player._item_inventory)
        if isinstance(itm, Item) and getattr(itm, "is_usable", True)
    ]
    pets = [
        (idx, pet)
        for idx, pet in enumerate(player.get_pets())
        if hasattr(pet, "max_health")
    ]
    bonus_fraction = 0.25

    def render(items, pet_list, note=""):
        _clear_console()
        print("=" * 70)
        print("LIBRARY STUDY DESK".center(70))
        print("=" * 70)
        print("Study an item with a pet for a +25% knowledge bonus.\n")
        if note:
            print(note + "\n")
        if not items:
            print("No usable items available.")
        else:
            print("Items:")
            for display_idx, (slot_idx, itm) in enumerate(items, 1):
                print(f"  {display_idx}. Slot {slot_idx + 1}: {itm}")
        print()
        if not pet_list:
            print("No pets are available to learn.")
        else:
            print("Pets:")
            for display_idx, (_, pet) in enumerate(pet_list, 1):
                element = getattr(pet, "element", "?")
                print(
                    f"  {display_idx}. {pet.name} [{element}] HP {pet.health}/{pet.max_health}"
                )
        print("\nPress Enter without typing to leave.")

    def apply_with_bonus(item, pet):
        base_result = item.apply_to_pet(pet)
        bonus_line = ""
        stat = getattr(item, "stat", None)
        if stat in Item.UPGRADEABLE_STATS:
            bonus_amount = max(1, math.ceil(item.power * bonus_fraction))
            if item.item_type == "temporary":
                if not hasattr(pet, "temporary_buffs"):
                    pet.temporary_buffs = {}
                pet.temporary_buffs[stat] = pet.temporary_buffs.get(stat, 0) + bonus_amount
            current = getattr(pet, stat, 0)
            new_value = current + bonus_amount
            setattr(pet, stat, new_value)
            if stat == "max_health":
                pet.health = min(pet.health + bonus_amount, pet.max_health)
            pretty = stat.replace("_", " ")
            bonus_line = f"Study bonus: +{bonus_amount} {pretty} ({current} → {new_value})"
        return base_result, bonus_line

    render(usable_items, pets)
    if not usable_items or not pets:
        input("\nPress Enter to leave the desk...")
        return

    while True:
        choice = input("\nChoose an item number to study (or press Enter to leave): ").strip()
        if choice == "":
            return
        if not choice.isdigit() or not (1 <= int(choice) <= len(usable_items)):
            render(usable_items, pets, "Invalid item selection. Try again.")
            continue
        item_slot, item = usable_items[int(choice) - 1]

        pet_choice = input("Select a pet number to receive the study bonus: ").strip()
        if not pet_choice.isdigit() or not (1 <= int(pet_choice) <= len(pets)):
            render(usable_items, pets, "Invalid pet selection. Try again.")
            continue
        pet = pets[int(pet_choice) - 1][1]

        result, bonus_line = apply_with_bonus(item, pet)
        player._item_inventory[item_slot] = "Empty"

        _clear_console()
        print("=" * 70)
        print("LIBRARY STUDY RESULT".center(70))
        print("=" * 70)
        print(f"\nUsed {item.name} with {pet.name}.")
        if result:
            print(result)
        if bonus_line:
            print(bonus_line)
        input("\nPress Enter to continue...")

        usable_items = [
            (idx, itm)
            for idx, itm in enumerate(player._item_inventory)
            if isinstance(itm, Item) and getattr(itm, "is_usable", True)
        ]
        pets = [
            (idx, pet)
            for idx, pet in enumerate(player.get_pets())
            if hasattr(pet, "max_health")
        ]
        if not usable_items or not pets:
            _clear_console()
            print("Nothing else to study right now.")
            input("\nPress Enter to return to the city...")
            return
        render(usable_items, pets)


def _select_battle_pet(player, current_pet, world_state):
    """Allow player to select which pet to use before battle. Returns selected pet."""
    import msvcrt
    from PetSpirit import PetSpirit
    
    living_pets = [p for p in player.get_pets() if isinstance(p, PetSpirit) and p.is_alive()]
    if not living_pets:
        return current_pet
    
    # If only one pet or current pet is the only choice, return it
    if len(living_pets) == 1:
        return living_pets[0]
    
    # Find current pet in the living list
    try:
        cursor = living_pets.index(current_pet)
    except ValueError:
        cursor = 0
    
    def draw_menu():
        _clear_console()
        print("SELECT BATTLE PET")
        print("=" * 40)
        print("Choose which pet will lead the battle:")
        print()
        
        for idx, pet in enumerate(living_pets):
            marker = "▶" if idx == cursor else " "
            status = f"{pet.health}/{pet.max_health} HP"
            print(f"{marker} {idx + 1}. {pet.name} [{pet.element}] - {status}")
        
        print()
        print("Arrow keys/W/S to navigate, Enter to select, ESC to cancel")
    
    draw_menu()
    
    while True:
        if msvcrt.kbhit():
            ch = msvcrt.getwch()
            if ch in ('\x00', '\xe0'):
                code = msvcrt.getwch()
                if code == 'H':  # Up arrow
                    cursor = max(0, cursor - 1)
                    draw_menu()
                elif code == 'P':  # Down arrow
                    cursor = min(len(living_pets) - 1, cursor + 1)
                    draw_menu()
            elif ch.lower() in ('w', 's'):
                if ch.lower() == 'w':
                    cursor = max(0, cursor - 1)
                else:
                    cursor = min(len(living_pets) - 1, cursor + 1)
                draw_menu()
            elif ch == '\r':  # Enter
                return living_pets[cursor]
            elif ch == '\x1b':  # ESC - use current pet
                return current_pet
        time.sleep(0.05)


def _check_for_cheat(player):
    """Check if any pet has all stats at 999+ (indicating cheating)."""
    for pet in player.get_pets():
        if (pet.health >= 999 and pet.max_health >= 999 and 
            pet.shield >= 999 and pet.max_shield >= 999 and
            pet.attack_damage >= 999 and pet.defense_power >= 999 and
            pet.level >= 999):
            return True
    return False


def _key_listener(world_state, areas, player_pos, running_flag, player, inventory_flag, redraw_flag, render_lock):
    import msvcrt

    def attempt_move(delta_y, delta_x):
        structure = world_state["structure"]
        y, x = player_pos[0], player_pos[1]
        target_y = y + delta_y
        target_x = x + delta_x
        if structure.is_walkable(target_y, target_x):
            with render_lock:
                structure.restore_cell(y, x)
                player_pos[0] = target_y
                player_pos[1] = target_x
                structure._structure[target_y][target_x] = PLAYER_CHAR
            _handle_post_move_event(
                world_state,
                areas,
                player,
                player_pos,
                (y, x),
                redraw_flag,
                render_lock,
            )

    while running_flag[0]:
        # Check for cheat detection
        if _check_for_cheat(player):
            _clear_console()
            print("=" * 60)
            print()
            print(get_text('story', 'cheat'))
            print()
            print("=" * 60)
            time.sleep(2.0)
            
            # Delete the savefile
            try:
                if os.path.exists('savegame.json'):
                    os.remove('savegame.json')
            except Exception:
                pass
            
            # Exit the game
            running_flag[0] = False
            break
        
        if msvcrt.kbhit():
            # Don't consume input if in battle or menu - let those handlers read it
            if world_state.get("in_battle") or world_state.get("in_menu"):
                time.sleep(0.02)
                continue
            
            keyboard = msvcrt.getwch()
            if not keyboard:
                continue
            
            if keyboard.lower() == 'w':
                attempt_move(-1, 0)
            elif keyboard.lower() == 's':
                attempt_move(1, 0)

            elif keyboard.lower() == 'a':
                attempt_move(0, -1)

            elif keyboard.lower() == 'd':
                attempt_move(0, 1)

            elif keyboard.lower() == 'q':
                # Open exit menu instead of immediate quit
                world_state["in_menu"] = True
                choice = _prompt_exit_menu(player, world_state)
                world_state["in_menu"] = False
                if choice == "continue":
                    redraw_flag[0] = True
                elif choice == "save_exit":
                    try:
                        _save_game("savegame.json", player, world_state)
                    except Exception as e:
                        _clear_console()
                        print(f"Save failed: {e}")
                        time.sleep(1.0)
                    running_flag[0] = False
                    break
                elif choice == "exit":
                    running_flag[0] = False
                    break
            elif keyboard.lower() == 'i' and not inventory_flag[0]:
                _open_inventory_screen(player, inventory_flag, redraw_flag)
            elif keyboard.lower() == 'l':
                # Toggle language
                lang = world_state.get('language', 'en')
                world_state['language'] = 'de' if lang == 'en' else 'en'
                _clear_console()
                print("=" * 40)
                print(f"Language set to: {world_state['language'].upper()}")
                print("Press any key to continue...")
                while not msvcrt.kbhit():
                    time.sleep(0.02)
                msvcrt.getwch()
                redraw_flag[0] = True
            elif keyboard.lower() == 'e':
                structure = world_state["structure"]
                
                # Check if in hospital - open healing menu if near the cross
                if world_state.get("name") == "hospital":
                    from Rooms import HospitalRoom
                    if isinstance(structure, HospitalRoom) and hasattr(structure, "_healing_cross_pos"):
                        cross_row, cross_col = structure._healing_cross_pos
                        y, x = player_pos[0], player_pos[1]
                        # Check if player is adjacent to the cross (1-cell proximity)
                        if abs(y - cross_row) <= 1 and abs(x - cross_col) <= 1:
                            world_state["in_menu"] = True
                            _open_hospital_healing_menu(player, world_state)
                            world_state["in_menu"] = False
                            redraw_flag[0] = True
                            time.sleep(0.02)
                            continue

                # Check if in library - open study desk menu when near the desk
                if world_state.get("name") == "library":
                    from Rooms import LibraryRoom
                    if isinstance(structure, LibraryRoom):
                        desk_row, desk_col = getattr(structure, "study_station", (None, None))
                        y, x = player_pos[0], player_pos[1]
                        if desk_row is not None and abs(y - desk_row) <= 1 and abs(x - desk_col) <= 1:
                            world_state["in_menu"] = True
                            _open_library_study_menu(player, world_state)
                            world_state["in_menu"] = False
                            redraw_flag[0] = True
                            time.sleep(0.02)
                            continue
                
                # Check if in firestation - display wall image if near the wall
                if world_state.get("name") == "fire_station":
                    from Rooms import FireStationRoom
                    from Items import AllStatItem
                    from translations import Translations
                    
                    if isinstance(structure, FireStationRoom):
                        y, x = player_pos[0], player_pos[1]
                        lang = world_state.get('language', 'en')
                        
                        # Check beidl wall (right side)
                        if hasattr(structure, "_wall_pos_beidl"):
                            wall_row, wall_col = structure._wall_pos_beidl
                            if abs(y - wall_row) <= 1 and abs(x - wall_col) <= 1:
                                world_state["in_menu"] = True
                                print("\033[2J\033[H")  # Clear screen
                                print(FireStationRoom.wall_image_beidl)
                                
                                # Show dialogue
                                dialogue_key = (lang, 'firestation', 'wall_image_beidl', 0, 'start')
                                dialogue = Translations.get(dialogue_key, "")
                                if dialogue:
                                    print(f"\n{dialogue}")
                                
                                # Give item if not already received
                                if not world_state.get('received_beidl_poster', False):
                                    beidl_item = AllStatItem(
                                        "Beidl Festival Memory",
                                        5,
                                        "A cherished memory of the town festival. Boosts all stats of all pets by 5.",
                                        "Epic"
                                    )
                                    _add_item_to_inventory(player, beidl_item)
                                    # Apply the buff to all pets immediately
                                    results = beidl_item.apply_to_all_pets(player)
                                    print(f"\n✓ Received: {beidl_item.name}!")
                                    for result in results:
                                        print(f"  {result}")
                                    world_state['received_beidl_poster'] = True
                                
                                print("\nPress any key to return...")
                                msvcrt.getwch()
                                world_state["in_menu"] = False
                                redraw_flag[0] = True
                                time.sleep(0.02)
                                continue
                        
                        # Check liebenstein wall (left side)
                        if hasattr(structure, "_wall_pos_liebenstein"):
                            wall_row, wall_col = structure._wall_pos_liebenstein
                            if abs(y - wall_row) <= 1 and abs(x - wall_col) <= 1:
                                world_state["in_menu"] = True
                                print("\033[2J\033[H")  # Clear screen
                                print(FireStationRoom.wall_image_liebenstein)
                                
                                # Show dialogue
                                dialogue_key = (lang, 'firestation', 'wall_image_liebenstein', 0, 'start')
                                dialogue = Translations.get(dialogue_key, "")
                                if dialogue:
                                    print(f"\n{dialogue}")
                                
                                # Give item if not already received
                                if not world_state.get('received_liebenstein_poster', False):
                                    liebenstein_item = AllStatItem(
                                        "Liebenstein Festival Memory",
                                        5,
                                        "A cherished memory of the village festival. Boosts all stats of all pets by 5.",
                                        "Epic"
                                    )
                                    _add_item_to_inventory(player, liebenstein_item)
                                    # Apply the buff to all pets immediately
                                    results = liebenstein_item.apply_to_all_pets(player)
                                    print(f"\n✓ Received: {liebenstein_item.name}!")
                                    for result in results:
                                        print(f"  {result}")
                                    world_state['received_liebenstein_poster'] = True
                                
                                print("\nPress any key to return...")
                                msvcrt.getwch()
                                world_state["in_menu"] = False
                                redraw_flag[0] = True
                                time.sleep(0.02)
                                continue
                
                # If standing near the chest in the basement, open inventory
                # with an extra 5x5 storage grid. Otherwise attempt transitions.
                opened_for_chest = False
                if world_state.get("name") == "city":
                    if _try_fishing_event(structure, player, world_state, player_pos):
                        redraw_flag[0] = True
                        time.sleep(0.02)
                        continue
                try:
                    if world_state.get("name") == "basement" and hasattr(structure, "_chest_bbox"):
                        top, left, bottom, right = structure._chest_bbox
                        y, x = player_pos[0], player_pos[1]
                        # consider adjacent (1-cell) proximity
                        if (top - 1) <= y <= (bottom + 1) and (left - 1) <= x <= (right + 1):
                            # open inventory with extra 5x5
                            if not inventory_flag[0]:
                                _open_inventory_with_extra(player, inventory_flag, redraw_flag, structure, extra=(5, 5))
                                opened_for_chest = True
                except Exception:
                    opened_for_chest = False

                if not opened_for_chest:
                    # Market table interaction
                    opened_for_market = False
                    try:
                        if world_state.get("name") == "market":
                            from Rooms import MarketRoom
                            if isinstance(structure, MarketRoom) and hasattr(structure, "table_positions"):
                                y, x = player_pos[0], player_pos[1]
                                # Check proximity to any trading table
                                for table_y, table_x in structure.table_positions:
                                    if abs(y - table_y) <= 1 and abs(x - table_x) <= 1:
                                        world_state["in_menu"] = True
                                        _open_market_trading(player, world_state, redraw_flag)
                                        world_state["in_menu"] = False
                                        opened_for_market = True
                                        break
                    except Exception:
                        opened_for_market = False

                if not opened_for_chest and not opened_for_market:
                    # NPC interaction: check proximity to any active NPC
                    y, x = player_pos[0], player_pos[1]
                    active_npcs = world_state.get('active_npcs', [])
                    npc_near = None
                    for npc in active_npcs:
                        ry, rx = npc.row, npc.col
                        if abs(y - ry) <= 1 and abs(x - rx) <= 1:
                            npc_near = npc
                            break
                    if npc_near:
                        world_state["in_menu"] = True
                        _open_npc_dialogue(npc_near, world_state, player)
                        world_state["in_menu"] = False
                        redraw_flag[0] = True
                        time.sleep(0.02)
                        continue
                    destination = _resolve_transition(structure, player_pos)
                    if destination:
                        with render_lock:
                            _perform_transition(
                                world_state,
                                areas,
                                destination,
                                player_pos,
                                redraw_flag,
                                player,
                            )
        time.sleep(0.02)
    
    # end of _key_listener
# Referenz (".\.specstory\history\2025-11-18_16-56Z-key-press-detection-for-player-movement-in-game.md")


def _place_npcs_on_map(world_state):
    """Place NPC markers on the current map based on registry."""
    area = world_state.get('name')
    structure = world_state.get('structure')
    registry = world_state.get('npc_registry')
    if not area or not structure or not registry:
        return
    # Precompute waypoints per area once
    if area == 'city' and not world_state.get('npc_waypoints_city'):
        world_state['npc_waypoints_city'] = _compute_city_waypoints(structure)
    if area == 'home' and not world_state.get('npc_waypoints_home'):
        world_state['npc_waypoints_home'] = _compute_home_waypoints(structure)

    active = []
    for npc in registry.get(area, []):
        # Center spawn on first placement in any area
        if not getattr(npc, '_initialized', False):
            cy, cx = structure.height // 2, structure.width // 2
            ny, nx = _nearest_walkable(structure, cy, cx)
            if ny is not None:
                npc.row, npc.col = ny, nx
            if area == 'city':
                npc._route_idx = 0
            npc._initialized = True
        r, c = npc.row, npc.col
        if 0 <= r < structure.height and 0 <= c < structure.width:
            glyph = getattr(npc, 'glyph', 'N')
            structure._structure[r][c] = glyph
            active.append(npc)
    world_state['active_npcs'] = active


def _move_npcs(world_state, player_pos):
    """Move NPCs along waypoints for the current area."""
    area = world_state.get('name')
    structure = world_state.get('structure')
    active = world_state.get('active_npcs', [])
    if not structure or not active:
        return

    if area == 'city':
        waypoints = world_state.get('npc_waypoints_city') or []
    elif area == 'home':
        waypoints = world_state.get('npc_waypoints_home') or []
    else:
        waypoints = []
    if not waypoints:
        return

    for npc in active:
        # restore previous cell
        try:
            structure.restore_cell(npc.row, npc.col)
        except Exception:
            pass
        # choose current target
        idx = getattr(npc, '_route_idx', 0) % len(waypoints)
        target = waypoints[idx]
        # compute next step via BFS
        step = _find_path_step(structure, (npc.row, npc.col), target, avoid=[tuple(player_pos)])
        if step:
            nr, nc = step
            npc.row, npc.col = nr, nc
            # if reached target, advance route
            if (nr, nc) == target:
                npc._route_idx = (idx + 1) % len(waypoints)
        # place NPC marker
        glyph = getattr(npc, 'glyph', 'N')
        structure._structure[npc.row][npc.col] = glyph

def _compute_city_waypoints(structure):
    """Scan city map for portal-adjacent cells to buildings and return them as waypoints."""
    house_targets = {"fire_station", "hospital", "library", "market", "city_hall"}
    points = set()
    for y in range(structure.height):
        for x in range(structure.width):
            dest = structure.get_portal_destination((y, x))
            if dest:
                name, _ = dest
                if name in house_targets:
                    points.add((y, x))
    # Sort for consistent routing
    return sorted(points)

def _compute_home_waypoints(structure):
    """Generate a small loop of waypoints in Home: center + portal-adjacent cells."""
    points = set()
    # center point
    cy, cx = structure.height // 2, structure.width // 2
    ny, nx = _nearest_walkable(structure, cy, cx)
    if ny is not None:
        points.add((ny, nx))
    # portal-adjacent targets
    for y in range(structure.height):
        for x in range(structure.width):
            dest = structure.get_portal_destination((y, x))
            if dest:
                # Home portals are on non-walkable border tiles.
                # Use the nearest walkable cell adjacent to the portal as a waypoint.
                wy, wx = _nearest_walkable(structure, y, x)
                if wy is not None:
                    points.add((wy, wx))
    pts = sorted(points)
    # ensure at least a few positions; otherwise sample neighbors around center
    if len(pts) < 3:
        for dy, dx in [(-2,0),(2,0),(0,-2),(0,2)]:
            ny, nx = _nearest_walkable(structure, cy + dy, cx + dx)
            if ny is not None:
                pts.append((ny, nx))
    return pts

def _nearest_walkable(structure, cy, cx):
    """Find the nearest walkable cell to (cy, cx)."""
    visited = set()
    q = deque([(cy, cx)])
    visited.add((cy, cx))
    while q:
        y, x = q.popleft()
        if 0 <= y < structure.height and 0 <= x < structure.width and structure.is_walkable(y, x):
            return y, x
        for dy, dx in [(-1,0),(1,0),(0,-1),(0,1)]:
            ny, nx = y + dy, x + dx
            if (ny, nx) not in visited and 0 <= ny < structure.height and 0 <= nx < structure.width:
                visited.add((ny, nx))
                q.append((ny, nx))
    return None, None

def _find_path_step(structure, start, target, avoid=None):
    """Return the next step toward target using BFS over walkable cells."""
    if not target:
        return None
    avoid = set(avoid or [])
    sy, sx = start
    ty, tx = target
    if (sy, sx) == (ty, tx):
        return (ty, tx)
    visited = set([start])
    q = deque([(start, None)])  # (pos, first_step)
    while q:
        (y, x), first = q.popleft()
        for dy, dx in [(-1,0),(1,0),(0,-1),(0,1)]:
            ny, nx = y + dy, x + dx
            if (ny, nx) in visited or (ny, nx) in avoid:
                continue
            if not (0 <= ny < structure.height and 0 <= nx < structure.width):
                continue
            if not structure.is_walkable(ny, nx):
                continue
            visited.add((ny, nx))
            step0 = first if first is not None else (ny, nx)
            if (ny, nx) == (ty, tx):
                return step0
            q.append(((ny, nx), step0))
    return None


def _get_dialogue_line(world_state, kind, name_or_key, part, quest_status):
    lang = world_state.get('language', 'en')
    key = (lang, kind, name_or_key, part, quest_status)
    if key in Translations:
        return Translations[key]
    # Fallbacks
    fallback_start = (lang, kind, name_or_key, 0, 'start')
    if fallback_start in Translations:
        return Translations[fallback_start]
    return "..."


def _update_npc_quest(npc, world_state, player=None):
    """Update and return the NPC's quest status using npc.quest.

    Returns one of 'start' | 'in_progress' | 'complete'.
    """
    # Default
    if not hasattr(npc, 'quest') or npc.quest is None:
        try:
            from NPC import NPC
            npc.quest = getattr(npc, 'quest', 'start')
        except Exception:
            pass

    # Mother quest logic: after all start parts (0,1,2), if no pet -> in_progress, else complete
    if npc.name == 'Mother' and player:

        if getattr(npc, 'part', 0) >= 2 or npc.quest != 'start':
            has_pet = bool(player.get_pets())
            npc.quest = 'complete' if has_pet else 'in_progress'
            # Repeat reminder while in_progress
            if not has_pet:
                npc.part = 0
        else:
            npc.quest = 'start'
        return npc.quest
    
    # Default for other NPCs
    npc.quest = npc.quest or 'start'
    return npc.quest


def _open_quest_dialogue(npc, world_state, player):
    """Handle dialogue and quest interactions with the Major NPC."""
    import msvcrt
    
    if not hasattr(player, 'quest_system'):
        return
    
    quest_system = player.quest_system
    active_quest = quest_system.get_active_quest()
    
    # Determine dialogue status
    if active_quest and not active_quest.is_completed():
        status = 'quest_active'
    elif active_quest and active_quest.is_completed():
        status = 'quest_complete'
    else:
        status = 'quest_offer'
    
    # Show dialogue
    _clear_console()
    print("=" * 60)
    print(f"{npc.name}")
    print("-" * 60)
    
    text = _get_dialogue_line(world_state, 'npc', npc.name, npc.part, status)
    print(text)
    print("=" * 60)
    
    # Handle quest states
    if status == 'quest_offer':
        # Offer a new quest
        print("\nYou have accepted a new quest!")
        new_quest = quest_system.offer_next_quest()
        quest_system.set_active_quest(new_quest)
        print(f"Quest: {new_quest.title}")
        print(f"Description: {new_quest.description}")
        print(f"Objective: Defeat {new_quest.enemies_to_kill} enemies")
        print(f"Reward: {new_quest.reward_item}")
    elif status == 'quest_active':
        # Show quest progress
        print(f"\nCurrent Quest: {active_quest.title}")
        print(f"Progress: {active_quest.progress()} enemies defeated")
        print(f"Description: {active_quest.description}")
    elif status == 'quest_complete':
        # Complete the quest and give reward
        print(f"\nQuest Completed: {active_quest.title}")
        reward = quest_system.complete_active_quest()
        if reward:
            player._item_inventory.append(reward)
            print(f"You received: {reward}")
    
    print("\n" + "=" * 60)
    print("\nPress any key to continue...")
    while not msvcrt.kbhit():
        time.sleep(0.02)
    msvcrt.getwch()



def _open_npc_dialogue(npc, world_state, player=None):
    import msvcrt
    
    # Special handling for the Major NPC - Quest system
    if npc.name == "Major" and player:
        _open_quest_dialogue(npc, world_state, player)
        return
    
    # Update quest and use npc.quest for dialogue status
    _update_npc_quest(npc, world_state, player)
    status = getattr(npc, 'quest', 'start')
    
    text = _get_dialogue_line(world_state, 'npc', npc.name, npc.part, status)
    _clear_console()
    print("=" * 60)
    print(f"{npc.name}")
    print("-" * 60)
    print(text)
    print("=" * 60)
    print("\nPress any key to continue...")
    while not msvcrt.kbhit():
        time.sleep(0.02)
    msvcrt.getwch()

    # Advance part if next exists, else loop back to 0
    next_part = npc.part + 1
    lang = world_state.get('language', 'en')
    if (lang, 'npc', npc.name, next_part, status) in Translations:
        npc.part = next_part
    else:
        # Keep 'in_progress' at part 0 (repeat reminder) until quest condition changes
        if status != 'in_progress':
            npc.part = 0


def _open_market_trading(player, world_state, redraw_flag):
    """Open the market trading interface where player can trade 4 temporary items for 1 permanent."""
    import msvcrt
    
    lang = world_state.get('language', 'en')
    
    # Show trading interface dialogue
    _clear_console()
    print("=" * 60)
    print("MARKET TRADING")

    print("-" * 60)
    text = _get_dialogue_line(world_state, 'market', 'trading_interface', 0, 'start')
    print(text)
    print("=" * 60)
    print("\nPress any key to continue...")
    while not msvcrt.kbhit():
        time.sleep(0.02)
    msvcrt.getwch()
    
    # Show inventory and let player select 4 temporary items
    selected_items = []
    selected_indices = []
    
    while len(selected_items) < 4:
        _clear_console()
        print("=" * 60)
        print(f"SELECT ITEMS FOR TRADE ({len(selected_items)}/4)")
        print("-" * 60)
        
        # Show inventory with numbers for selection
        temp_items = []
        temp_indices = []
        for i, item in enumerate(player._item_inventory):
            if isinstance(item, Item) and item.item_type == "temporary" and i not in selected_indices:
                temp_items.append(item)
                temp_indices.append(i)
        
        if not temp_items:
            print("\nNo temporary items available to trade!")
            print("=" * 60)
            print("\nPress any key to continue...")
            while not msvcrt.kbhit():
                time.sleep(0.02)
            msvcrt.getwch()
            redraw_flag[0] = True
            return
        
        for idx, item in enumerate(temp_items, 1):
            print(f"{idx}. {item.name} [{item.rarity}] - {item.description}")
        
        if selected_items:
            print(f"\nSelected ({len(selected_items)}/4):")
            for item in selected_items:
                print(f"  ✓ {item.name} [{item.rarity}]")
        
        print("\n" + "-" * 60)
        print("Enter item number (1-{}):".format(len(temp_items)), end=" ")
        
        choice_str = ""
        while True:
            if msvcrt.kbhit():
                char = msvcrt.getwch()
                if char == '\r':
                    print()
                    break
                elif char.isdigit():
                    choice_str += char
                    print(char, end="", flush=True)
                elif char == '\x08':  # Backspace
                    if choice_str:
                        choice_str = choice_str[:-1]
                        print('\b \b', end="", flush=True)
            time.sleep(0.01)
        
        try:
            choice = int(choice_str)
            if 1 <= choice <= len(temp_items):
                selected_items.append(temp_items[choice - 1])
                selected_indices.append(temp_indices[choice - 1])
            else:
                print("Invalid selection!")
                time.sleep(1)
        except ValueError:
            print("Invalid input!")
            time.sleep(1)
    
    # Perform the trade: determine rarity from selected items
    item_rarities = [item.rarity for item in selected_items]
    # Use the rarity of the first item as the trade rarity (they should all be temporary)
    trade_rarity = selected_items[0].rarity
    
    # Generate a random permanent item of the same rarity
    from Items import _get_base_power_for_stat, _generate_permanent_item_name
    
    stat = random.choice(Item.UPGRADEABLE_STATS)
    
    # Determine power multiplier based on rarity
    rarity_multiplier = {
        "Common": 1.0,
        "Rare": 1.5,
        "Epic": 2.0,
        "Legendary": 3.0
    }
    
    power_mult = rarity_multiplier.get(trade_rarity, 1.0)
    base_power = _get_base_power_for_stat(stat, world_state.get("dungeon_floor", 1))
    power = int(base_power * power_mult)
    
    name = _generate_permanent_item_name(stat, trade_rarity)
    description = f"Permanently increases {stat.replace('_', ' ')}"
    
    permanent_item = Item(name, "permanent", stat, power, description, trade_rarity)
    
    # Remove selected items from inventory
    for idx in sorted(selected_indices, reverse=True):
        if idx < len(player._item_inventory):
            player._item_inventory[idx] = "Empty"
    
    # Add the new permanent item
    _add_item_to_inventory(player, permanent_item)
    
    # Show trade result
    _clear_console()
    print("=" * 60)
    print("TRADE SUCCESSFUL!")
    print("-" * 60)
    print(f"\nYou traded 4 temporary items for:")
    print(f"\n✓ {permanent_item.name}")
    print(f"  Rarity: {permanent_item.rarity}")
    print(f"  Effect: {permanent_item.description}")
    print(f"  Power: +{permanent_item.power}")
    print("\n" + "=" * 60)
    print("\nPress any key to continue...")
    while not msvcrt.kbhit():
        time.sleep(0.02)
    msvcrt.getwch()
    
    redraw_flag[0] = True


def _resolve_transition(structure, player_pos):
    y, x = player_pos
    neighbors = [
        (y - 1, x),
        (y + 1, x),
        (y, x - 1),
        (y, x + 1),
    ]

    for ny, nx in neighbors:
        if 0 <= ny < structure.height and 0 <= nx < structure.width:
            destination = structure.get_portal_destination((ny, nx))
            if destination:
                return destination
    return None


def _perform_transition(world_state, areas, destination_info, player_pos, redraw_flag, player=None):
    current_structure = world_state["structure"]
    current_structure.restore_cell(player_pos[0], player_pos[1])

    destination_name, entry_key = destination_info
    
    # Reset dungeon floor to 1 when leaving the dungeon
    from Rooms import Dungeon
    if isinstance(current_structure, Dungeon) and destination_name != "dungeon":
        world_state["dungeon_floor"] = 1
    
    # Special handling for dungeon floors: generate or advance floors as needed
    if destination_name == "dungeon":
        # Check if player has a healthy pet before entering dungeon
        if player and entry_key != "next_floor":  # Don't check when advancing floors (already inside)
            active_pet = player.get_first_living_pet()
            if not active_pet:
                _clear_console()
                print("=" * 60)
                print("DUNGEON ENTRANCE BLOCKED")
                print("=" * 60)
                print()
                print("You need a healthy pet to enter the dungeon!")
                print()
                print("TIP: Visit the HOSPITAL in the city to heal your pets.")
                print()
                print("=" * 60)
                print("\nPress any key to continue...")
                import msvcrt
                while not msvcrt.kbhit():
                    time.sleep(0.02)
                msvcrt.getwch()
                redraw_flag[0] = True
                return
        
        dungeon = areas.get("dungeon")
        if dungeon is None:
            # no dungeon area configured
            return
        # advancing to next floor requires all enemies defeated
        if entry_key == "next_floor" and not dungeon.can_advance():
            # block transition until enemies are defeated
            _clear_console()
            print("You cannot proceed to the next floor until all enemies are defeated.")
            time.sleep(1.0)
            redraw_flag[0] = True
            return
        # If moving to next floor, increment floor counter and regenerate
        if entry_key == "next_floor":
            world_state["dungeon_floor"] = world_state.get("dungeon_floor", 1) + 1
            dungeon.generate_floor(world_state["dungeon_floor"])
        else:
            # entering the dungeon from city or re-entering: ensure current floor is generated
            dungeon.generate_floor(world_state.get("dungeon_floor", 1))
        new_structure = dungeon
    else:
        new_structure = areas[destination_name]
    spawn_row, spawn_col = _find_spawn_cell(
        new_structure,
        new_structure.get_entry_spawn(entry_key),
    )
    new_structure._structure[spawn_row][spawn_col] = PLAYER_CHAR

    _clear_console()
    player_pos[0] = spawn_row
    player_pos[1] = spawn_col
    world_state["structure"] = new_structure
    world_state["name"] = destination_name
    # Update active area for rendering rules (e.g., enemy color in city vs dungeon)
    try:
        global ACTIVE_AREA
        ACTIVE_AREA = destination_name
    except Exception:
        pass
    _place_npcs_on_map(world_state)
    redraw_flag[0] = True


def _find_spawn_cell(structure, preferred):
    row = min(max(1, preferred[0]), structure.height - 2)
    col = min(max(1, preferred[1]), structure.width - 2)
    if structure.is_walkable(row, col):
        return row, col

    for i in range(1, structure.height - 1):
        for j in range(1, structure.width - 1):
            if structure.is_walkable(i, j):
                return i, j
    return 1, 1

def _move_cursor(row: int, col: int):
    # ANSI escape sequence to move cursor (1-based)
    sys.stdout.write(f"\x1b[{row};{col}H")


def _hide_cursor():
    sys.stdout.write('\x1b[?25l')


def _show_cursor():
    sys.stdout.write('\x1b[?25h')


def _open_inventory_screen(player: Player, inventory_flag, redraw_flag):
    """Interactive inventory screen with cursor-based item selection.
    
    Use arrow keys or WASD to navigate, Enter to use selected item.
    Press Esc to return to the game.
    """
    import msvcrt

    inventory_flag[0] = True
    
    # Calculate grid dimensions for items - increased size
    ITEM_COLS = 5
    ITEM_ROWS = 4  # Increased from 2 to 4 rows
    total_item_slots = ITEM_COLS * ITEM_ROWS
    
    # Ensure inventory has enough slots
    while len(player._item_inventory) < total_item_slots:
        player._item_inventory.append("Empty")
    
    selected_idx = 0  # Current cursor position
    
    def get_item_display_name(item):
        """Get a short display name for an item."""
        if isinstance(item, Item):
            # Show item name with type symbol
            type_symbol = "∞" if item.item_type == "permanent" else "⏳"
            # Truncate name to fit
            name = item.name[:12]
            return f"{name} {type_symbol}"
        else:
            return str(item)
    
    def draw_inventory_with_cursor(cursor_pos):
        _clear_console()
        
        # Display items grid with cursor
        print("=" * 90)
        print("INVENTORY - ITEMS".center(90))
        print("=" * 90)
        
        SLOT_WIDTH = 15  # Fixed width for each slot
        
        for row in range(ITEM_ROWS):
            # Build the row display
            items_in_row = []
            for col in range(ITEM_COLS):
                idx = row * ITEM_COLS + col
                if idx < len(player._item_inventory):
                    item = player._item_inventory[idx]
                    item_str = get_item_display_name(item)
                    # Ensure fixed width by truncating then centering
                    if len(item_str) > SLOT_WIDTH:
                        item_str = item_str[:SLOT_WIDTH]
                    item_str = item_str.center(SLOT_WIDTH)
                    
                    if idx == cursor_pos:
                        items_in_row.append(f"▶[{item_str}]◀")
                    else:
                        items_in_row.append(f" [{item_str}] ")
                else:
                    empty_str = "Empty".center(SLOT_WIDTH)
                    items_in_row.append(f" [{empty_str}] ")
            print("".join(items_in_row))
        
        # Show detailed info about selected item
        if 0 <= cursor_pos < len(player._item_inventory):
            selected_item = player._item_inventory[cursor_pos]
            if isinstance(selected_item, Item):
                print("\n" + "-" * 90)
                print(f"Selected: {selected_item}")
                print(f"  {selected_item.description}")
                print("-" * 90)
        
        print("\n" + "=" * 90)
        print("PETS".center(90))
        print("=" * 90)
        
        # Display pets - show up to 4 pets with Empty padding
        from PetSpirit import PetSpirit
        display_pets = list(player._pet_inventory[:4])  # Get first 4 pets
        # Pad with Empty if needed
        while len(display_pets) < 4:
            display_pets.append("Empty")
        
        for idx, pet in enumerate(display_pets, 1):
            if isinstance(pet, PetSpirit):
                status = f"HP:{pet.health}/{pet.max_health}"
                print(f"  {idx}. {pet.name} ({pet.element} Lv.{pet.level}) - {status}")
            elif pet == "Empty":
                print(f"  {idx}. Empty")
            else:
                print(f"  {idx}. {pet}")
        
        # Debug: Show total item count
        item_count = sum(1 for item in player._item_inventory if isinstance(item, Item))
        print(f"\n[Debug: {item_count} items in inventory, {len(player._item_inventory)} total slots]")
        
        print("\n" + "=" * 90)
        print("Arrow Keys/WASD: Navigate | Enter: Use Item | Esc: Exit | 1-4: Pet stats")
        print("=" * 90)

    def show_pet_details_by_index(pet_idx: int):
        from PetSpirit import PetSpirit

        if pet_idx < 1 or pet_idx > 4 or pet_idx > len(player._pet_inventory):
            return
        pet = player._pet_inventory[pet_idx - 1]  # Convert 1-based to 0-based index
        if not isinstance(pet, PetSpirit):
            _clear_console()
            print("No pet in that slot.")
            time.sleep(0.8)
            draw_inventory_with_cursor(selected_idx)
            return

        _clear_console()
        print(_format_pet_details(pet))
        print("\nPress any key to return...")
        while not msvcrt.kbhit():
            time.sleep(0.02)
        msvcrt.getwch()
        draw_inventory_with_cursor(selected_idx)

    draw_inventory_with_cursor(selected_idx)

    while True:
        if msvcrt.kbhit():
            key = msvcrt.getwch()
            
            if key == '\u001b':  # Esc
                break
            elif key in ('\x00', '\xe0'):  # Arrow keys
                code = msvcrt.getwch()
                if code == 'H':  # Up
                    selected_idx = max(0, selected_idx - ITEM_COLS)
                    draw_inventory_with_cursor(selected_idx)
                elif code == 'P':  # Down
                    selected_idx = min(total_item_slots - 1, selected_idx + ITEM_COLS)
                    draw_inventory_with_cursor(selected_idx)
                elif code == 'K':  # Left
                    selected_idx = max(0, selected_idx - 1)
                    draw_inventory_with_cursor(selected_idx)
                elif code == 'M':  # Right
                    selected_idx = min(total_item_slots - 1, selected_idx + 1)
                    draw_inventory_with_cursor(selected_idx)
            elif key.lower() == 'w':  # Up
                selected_idx = max(0, selected_idx - ITEM_COLS)
                draw_inventory_with_cursor(selected_idx)
            elif key.lower() == 's':  # Down
                selected_idx = min(total_item_slots - 1, selected_idx + ITEM_COLS)
                draw_inventory_with_cursor(selected_idx)
            elif key.lower() == 'a':  # Left
                selected_idx = max(0, selected_idx - 1)
                draw_inventory_with_cursor(selected_idx)
            elif key.lower() == 'd':  # Right
                selected_idx = min(total_item_slots - 1, selected_idx + 1)
                draw_inventory_with_cursor(selected_idx)
            elif key.isdigit():
                # Allow quick pet stat view with number keys (1-4)
                show_pet_details_by_index(int(key) - 1)
            elif key == '\r':  # Enter - use selected item
                if 0 <= selected_idx < len(player._item_inventory):
                    item = player._item_inventory[selected_idx]
                    
                    if isinstance(item, Item):
                        if not getattr(item, 'is_usable', True):
                            _clear_console()
                            print("=" * 60)
                            print(f"CANNOT USE: {item.name}")
                            print("=" * 60)
                            print(f"\nThis item is a passive effect and cannot be used directly.\n")
                            print("=" * 60)
                            print("\nPress any key to continue...")
                            while not msvcrt.kbhit():
                                time.sleep(0.02)
                            msvcrt.getwch()
                            draw_inventory_with_cursor(selected_idx)
                        else:
                            active_pet = player.get_first_living_pet()
                            if active_pet:
                                # Use the item
                                result = item.apply_to_pet(active_pet)
                                # Remove the item from inventory
                                player._item_inventory[selected_idx] = "Empty"
                                
                                # Show result
                                _clear_console()
                                print("=" * 60)
                                print(f"ITEM USED: {item.name}")
                                print("=" * 60)
                                print(f"\n{result}\n")
                                print("=" * 60)
                                print("\nPress any key to continue...")
                                while not msvcrt.kbhit():
                                    time.sleep(0.02)
                                msvcrt.getwch()
                                draw_inventory_with_cursor(selected_idx)
                        
                    elif item != "Empty":
                        _clear_console()
                        print(f"Cannot use: {item}")
                        time.sleep(1.0)
                        draw_inventory_with_cursor(selected_idx)
                    else:
                        _clear_console()
                        print("You need a living pet to use items!")
                        time.sleep(1.0)
                        draw_inventory_with_cursor(selected_idx)
        time.sleep(0.02)

    _clear_console()
    inventory_flag[0] = False
    redraw_flag[0] = True


def _inventory_move(area: str, cursor_idx: int, direction: str, sizes: dict[str, tuple[int, int]]):
    """Helper to move inventory cursor across chest/items/pets grids.

    sizes maps area name to (rows, cols).
    Returns updated (area, cursor_idx).
    """
    rows, cols = sizes[area]
    row = cursor_idx // cols
    col = cursor_idx % cols

    if direction == 'up':
        if area == 'chest':
            row = max(0, row - 1)
            cursor_idx = row * cols + min(col, cols - 1)
        elif area == 'items':
            if row == 0:
                # move into chest from top of items
                area = 'chest'
                c_rows, c_cols = sizes['chest']
                row = c_rows - 1
                cursor_idx = row * c_cols + min(col, c_cols - 1)
            else:
                row = max(0, row - 1)
                cursor_idx = row * cols + min(col, cols - 1)
        elif area == 'pets':
            if row == 0:
                # move into items from top of pets
                area = 'items'
                i_rows, i_cols = sizes['items']
                row = i_rows - 1
                cursor_idx = row * i_cols + min(col, i_cols - 1)
            else:
                row = max(0, row - 1)
                cursor_idx = row * cols + min(col, cols - 1)

    elif direction == 'down':
        if area == 'chest':
            c_rows, c_cols = sizes['chest']
            if row == c_rows - 1:
                area = 'items'
                i_rows, i_cols = sizes['items']
                row = 0
                cursor_idx = row * i_cols + min(col, i_cols - 1)
            else:
                row = min(c_rows - 1, row + 1)
                cursor_idx = row * c_cols + min(col, c_cols - 1)
        elif area == 'items':
            i_rows, i_cols = sizes['items']
            if row == i_rows - 1:
                area = 'pets'
                p_rows, p_cols = sizes['pets']
                row = 0
                cursor_idx = row * p_cols + min(col, p_cols - 1)
            else:
                row = min(i_rows - 1, row + 1)
                cursor_idx = row * i_cols + min(col, i_cols - 1)
        elif area == 'pets':
            p_rows, p_cols = sizes['pets']
            row = min(p_rows - 1, row + 1)
            cursor_idx = row * p_cols + min(col, p_cols - 1)

    elif direction == 'left':
        if col > 0:
            col -= 1
            cursor_idx = row * cols + col
        else:
            if area == 'chest':
                area = 'pets'
                _, p_cols = sizes['pets']
                cursor_idx = 0
            elif area == 'items':
                area = 'chest'
                cursor_idx = 0
            elif area == 'pets':
                area = 'items'
                cursor_idx = 0

    elif direction == 'right':
        if col < cols - 1:
            col += 1
            cursor_idx = row * cols + col
        else:
            if area == 'chest':
                area = 'items'
                cursor_idx = 0
            elif area == 'items':
                area = 'pets'
                cursor_idx = 0
            elif area == 'pets':
                area = 'chest'
                cursor_idx = 0

    return area, cursor_idx


def _open_inventory_with_extra(player: Player, inventory_flag, redraw_flag, structure, extra=(5, 5)):
    """Interactive inventory + chest UI allowing swapping between player and chest.

    Navigation: arrow keys or WASD. Enter selects a slot; selecting two slots
    swaps their contents. Esc closes the UI. The chest contents are read from
    `structure._chest_contents` and written back on swap.
    """
    import msvcrt
    from PetSpirit import PetSpirit

    inventory_flag[0] = True
    # convenience aliases
    p = player
    chest = getattr(structure, "_chest_contents", None)
    if chest is None:
        # initialize if missing
        chest = ["Empty"] * (extra[0] * extra[1])
        setattr(structure, "_chest_contents", chest)

    # prepare player item list (ensure fixed size, aligned with main inventory)
    P_COLS = 5
    P_ROWS = 4
    P_SLOTS = P_ROWS * P_COLS
    if len(p._item_inventory) < P_SLOTS:
        p._item_inventory.extend(["Empty"] * (P_SLOTS - len(p._item_inventory)))

    C_ROWS, C_COLS = 3, 3  # Chest grid size (rows, cols)
    C_SLOTS = C_ROWS * C_COLS
    if len(chest) < C_SLOTS:
        chest.extend(["Empty"] * (C_SLOTS - len(chest)))
    else:
        chest = chest[:C_SLOTS]
        structure._chest_contents = chest

    # Prepare pet inventory (2x2) - work on a fixed-size copy during UI
    PET_COLS = 2
    PET_ROWS = 2
    PET_SLOTS = PET_ROWS * PET_COLS
    working_pets = list(p._pet_inventory[:PET_SLOTS])
    if len(working_pets) < PET_SLOTS:
        working_pets.extend(["Empty"] * (PET_SLOTS - len(working_pets)))

    selected = None  # (area, idx)
    area = "chest"  # Start in chest
    cursor_idx = 0
    status_msg = ""

    def can_place(target_area: str, value) -> bool:
        """Enforce that items stay in ITEMS slots and pets stay in PETS slots."""
        if target_area == "items":
            return isinstance(value, Item) or value in ("Empty", None)
        if target_area == "pets":
            return isinstance(value, PetSpirit) or value in ("Empty", None)
        return True  # chest accepts both

    def show_pet_details(pet):
        if not isinstance(pet, PetSpirit):
            _clear_console()
            print("No pet in this slot.")
            time.sleep(0.8)
            return

        _clear_console()
        print(_format_pet_details(pet))
        print("\nPress any key to return...")
        while not msvcrt.kbhit():
            time.sleep(0.02)
        msvcrt.getwch()

    def draw_ui():
        _clear_console()

        SLOT_WIDTH = 15

        def render_grid(title, data, rows, cols, area_name):
            print("=" * 90)
            print(title.center(90))
            print("=" * 90)

            for r in range(rows):
                row_slots = []
                for c in range(cols):
                    idx = r * cols + c
                    label = data[idx]
                    # trim then center to fixed width
                    label_disp = label[:SLOT_WIDTH]
                    label_disp = label_disp.center(SLOT_WIDTH)

                    is_cursor = (area == area_name and cursor_idx == idx)
                    is_selected = (selected is not None and selected[0] == area_name and selected[1] == idx)
                    if is_cursor:
                        row_slots.append(f"▶[{label_disp}]◀")
                    elif is_selected:
                        row_slots.append(f"*[{label_disp}]*")
                    else:
                        row_slots.append(f" [{label_disp}] ")
                print("".join(row_slots))
            print()

        prepared_player = [str(x) for x in p._item_inventory]
        prepared_pets = [str(x) for x in working_pets]  # Use working copy for display
        prepared_chest = [str(x) for x in chest]

        # Build display-safe copies without mutating underlying inventories
        display_player = prepared_player[:P_SLOTS]
        if len(display_player) < P_SLOTS:
            display_player.extend(["Empty"] * (P_SLOTS - len(display_player)))

        display_pets = prepared_pets  # Already padded in working_pets

        display_chest = prepared_chest[:C_SLOTS]
        if len(display_chest) < C_SLOTS:
            display_chest.extend(["Empty"] * (C_SLOTS - len(display_chest)))

        render_grid("CHEST", display_chest, C_ROWS, C_COLS, "chest")
        render_grid("ITEMS", display_player, P_ROWS, P_COLS, "items")
        render_grid("PETS", display_pets, PET_ROWS, PET_COLS, "pets")

        if selected:
            print(f"Selected: {selected[0]} slot {selected[1]}")
        print("Navigate: arrows / WASD. Enter: select/swap. Esc: close.")
        print("Press V on a pet slot to view its stats.")
        if status_msg:
            print(status_msg)

    draw_ui()

    while True:
        if msvcrt.kbhit():
            ch = msvcrt.getwch()
            if ch in ('\x00', '\xe0'):
                # special key (arrows)
                code = msvcrt.getwch()
                sizes = {
                    'chest': (C_ROWS, C_COLS),
                    'items': (P_ROWS, P_COLS),
                    'pets': (PET_ROWS, PET_COLS),
                }
                dmap = {'H': 'up', 'P': 'down', 'K': 'left', 'M': 'right'}
                area, cursor_idx = _inventory_move(area, cursor_idx, dmap[code], sizes)
            else:
                # normal keys
                if ch.lower() in ('w', 'a', 's', 'd'):
                    sizes = {
                        'chest': (C_ROWS, C_COLS),
                        'items': (P_ROWS, P_COLS),
                        'pets': (PET_ROWS, PET_COLS),
                    }
                    dmap = {'w': 'up', 's': 'down', 'a': 'left', 'd': 'right'}
                    area, cursor_idx = _inventory_move(area, cursor_idx, dmap[ch.lower()], sizes)
                elif ch == '\r':
                    # Enter: select or swap
                    if selected is None:
                        selected = (area, cursor_idx)
                        status_msg = ""
                    else:
                        # perform swap between selected and current
                        sa, si = selected
                        ca, ci = area, cursor_idx
                        
                        # Import PetSpirit to check instance type
                        # helper to get/set items
                        def get_item(a, i):
                            if a == 'items':
                                return p._item_inventory[i]
                            elif a == 'pets':
                                return working_pets[i]
                            else:  # chest
                                return chest[i]
                        
                        def set_item(a, i, val):
                            if a == 'items':
                                p._item_inventory[i] = val
                            elif a == 'pets':
                                working_pets[i] = val
                            else:  # chest
                                chest[i] = val

                        a_item = get_item(sa, si)
                        b_item = get_item(ca, ci)

                        # Validate destination compatibility
                        if not can_place(sa, b_item) or not can_place(ca, a_item):
                            status_msg = (
                                "Only items fit in ITEMS slots and only pets fit in PETS slots. "
                                "Use the chest to transfer between them."
                            )
                            selected = None
                            draw_ui()
                            continue
                        
                        # Perform the swap
                        set_item(sa, si, b_item)
                        set_item(ca, ci, a_item)

                        status_msg = ""
                        
                        selected = None
                        # persist chest back to structure
                        structure._chest_contents = chest
                elif ch.lower() == 'v' and area == 'pets':
                    pet = working_pets[cursor_idx] if cursor_idx < len(working_pets) else None
                    show_pet_details(pet)
                elif ch == '\x1b':
                    # Esc -> close
                    break
            draw_ui()
        time.sleep(0.02)

    # Persist pet inventory back to player, dropping placeholder slots
    p._pet_inventory = [pet for pet in working_pets if pet != "Empty"]

    _clear_console()
    inventory_flag[0] = False
    redraw_flag[0] = True


def print_full(structure):
    # Clear screen, move to top-left, and print full structure with header
    sys.stdout.write('\x1b[2J')
    sys.stdout.write('\x1b[H')
    sys.stdout.write(f"{structure.name}\n")
    for row in structure._structure:
        rendered = ''.join(_render_char(ch) for ch in row)
        sys.stdout.write(rendered + '\n')
    sys.stdout.flush()


def update_changes(structure, prev_structure):
    # Only write characters that changed since prev_structure
    row_offset = 1  # account for header line that sits above the grid
    for i, (prev_row, new_row) in enumerate(zip(prev_structure, structure._structure)):
        for j, (pc, nc) in enumerate(zip(prev_row, new_row)):
            if pc != nc:
                _move_cursor(i + 1 + row_offset, j + 1)
                sys.stdout.write(_render_char(nc))
    sys.stdout.flush()
    

def _render_char(char):
    # Only color enemies in dungeon; neutral 'E' in city for signage
    if char == 'E':
        try:
            if ACTIVE_AREA == 'dungeon':
                return COLOR_MAP.get('E', 'E')
            return 'E'
        except NameError:
            return COLOR_MAP.get('E', 'E')
    return COLOR_MAP.get(char, char)
# Referenz (".\.specstory\history\2025-11-18_16-56Z-key-press-detection-for-player-movement-in-game.md")


def _redraw_npcs(structure, npcs):
    """Force redraw of NPC cells to show blink without full screen refresh."""
    row_offset = 1  # account for header line
    for npc in npcs:
        try:
            _move_cursor(npc.row + 1 + row_offset, npc.col + 1)
            glyph = getattr(npc, 'glyph', 'N')
            if 'NPC_BLINK_ON' in globals() and NPC_BLINK_ON:
                sys.stdout.write(f"\x1b[5m{glyph}\x1b[0m")
            else:
                sys.stdout.write(glyph)
        except Exception:
            continue
    sys.stdout.flush()


def _load_game(path, areas):
    
    """Load game state from JSON file. Returns (player, world_state) or (None, None)."""
    if not os.path.exists(path):
        return None, None
    try:
        from PetSpirit import PetSpirit, Card
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        pinfo = data.get('player', {})
        player = Player(name=pinfo.get('name', 'Player'))
        player.score = pinfo.get('score', 0)
        
        # Load items - deserialize Item objects
        player._item_inventory = []
        for item_data in pinfo.get('items', []):
            if isinstance(item_data, dict) and item_data.get('_type') == 'Item':
                item = Item(
                    name=item_data['name'],
                    item_type=item_data['item_type'],
                    stat=item_data['stat'],
                    power=item_data['power'],
                    description=item_data['description'],
                    rarity=item_data.get('rarity', 'Common')
                )
                player._item_inventory.append(item)
            else:
                player._item_inventory.append(str(item_data))
        
        # Load quest system
        from Quests import QuestSystem
        if pinfo.get('quests'):
            player.quest_system = QuestSystem.from_dict(pinfo['quests'])
        else:
            player.quest_system = QuestSystem()
        
        player._pet_inventory = []
        for pd in pinfo.get('pets', []):
            if isinstance(pd, dict) and 'name' in pd and 'element' in pd:
                pet = PetSpirit(
                    pd['name'],
                    pd['element'],
                    level=pd.get('level', 1),
                    health=pd.get('max_health', 100),
                    ad=pd.get('attack_damage', 10),
                    shield=pd.get('max_shield', 0),
                    defense_power=pd.get('defense_power', 0),
                )
                pet.max_health = pd.get('max_health', pet.max_health)
                pet.health = min(pd.get('health', pet.max_health), pet.max_health)
                pet.max_shield = pd.get('max_shield', pet.max_shield)
                pet.shield = min(pd.get('shield', 0), pet.max_shield)
                
                # Restore temporary buffs if they exist
                if 'temporary_buffs' in pd:
                    pet.temporary_buffs = pd['temporary_buffs']
                
                cards = pd.get('cards', {})
                for ctype, cinfo in cards.items():
                    if cinfo:
                        pet.add_card(
                            ctype,
                            Card(
                                cinfo['name'],
                                cinfo['type'],
                                cinfo['power'],
                                cinfo.get('description', ''),
                                cinfo.get('effect'),
                            ),
                        )
                player._pet_inventory.append(pet)
            else:
                player._pet_inventory.append(str(pd))

        winfo = data.get('world', {})
        area_name = winfo.get('area', 'home')
        dungeon_floor = winfo.get('dungeon_floor', 1)
        pos = winfo.get('player_pos', [None, None])

        # Select structure
        structure = areas.get(area_name, areas.get('home'))
        # Handle dungeon regeneration
        if area_name == 'dungeon' and 'dungeon' in areas:
            areas['dungeon'].generate_floor(dungeon_floor)
            structure = areas['dungeon']

        # Determine spawn
        if isinstance(pos, list) and len(pos) == 2 and all(isinstance(x, int) for x in pos):
            spawn_row, spawn_col = pos
            spawn_row, spawn_col = _find_spawn_cell(structure, (spawn_row, spawn_col))
        else:
            spawn_row, spawn_col = _find_spawn_cell(structure, structure.get_spawn_position())

        world_state = {
            'name': area_name,
            'structure': structure,
            'dungeon_floor': dungeon_floor,
            'in_battle': False,
            'in_menu': False,
            'player_pos': [spawn_row, spawn_col],
            'language': winfo.get('language', 'en'),
            'intro_played': winfo.get('intro_played', True),
            'quest_status': 'start',
            'water_pet_caught': winfo.get('water_pet_caught', False),
        }

        # Restore water pet if it was caught and not already in the pet list
        if winfo.get('water_pet_caught', False):
            water_pet_exists = any(
                hasattr(p, 'name') and p.name == 'Droplet' 
                for p in player._pet_inventory
            )
            if not water_pet_exists:
                water_pet = _create_water_pet()
                player.add_pet(water_pet)

        return player, world_state
    except Exception:
        return None, None
def _save_game(path, player: Player, world_state: dict):
    """Serialize minimal game state to a JSON file."""
    from PetSpirit import PetSpirit, Card

    def serialize_card(card):
        if card is None:
            return None
        return {
            "name": card.name,
            "type": card.card_type,
            "power": card.power,
            "description": card.description,
            "effect": getattr(card, "effect", None),
        }

    def serialize_item(item):
        if isinstance(item, Item):
            return {
                "_type": "Item",
                "name": item.name,
                "item_type": item.item_type,
                "stat": item.stat,
                "power": item.power,
                "description": item.description,
                "rarity": item.rarity,
            }
        return str(item)

    def serialize_pet(p):
        if not isinstance(p, PetSpirit):
            return str(p)
        pet_data = {
            "name": p.name,
            "element": p.element,
            "level": p.level,
            "health": p.health,
            "max_health": p.max_health,
            "shield": p.shield,
            "max_shield": p.max_shield,
            "attack_damage": p.attack_damage,
            "defense_power": p.defense_power,
            "cards": {k: serialize_card(v) for k, v in p.cards.items()},
        }
        # Save temporary buffs if they exist
        if hasattr(p, 'temporary_buffs'):
            pet_data["temporary_buffs"] = p.temporary_buffs
        return pet_data

    data = {
        "player": {
            "name": player.name,
            "score": player.score,
            "items": [serialize_item(x) for x in getattr(player, "_item_inventory", [])],
            "pets": [serialize_pet(x) for x in getattr(player, "_pet_inventory", [])],
            "quests": player.quest_system.to_dict() if hasattr(player, "quest_system") else None,
        },
        "world": {
            "area": world_state.get("name"),
            "dungeon_floor": world_state.get("dungeon_floor"),
            "player_pos": world_state.get("player_pos"),
            "language": world_state.get("language", "en"),
            "intro_played": world_state.get("intro_played", True),
            "water_pet_caught": world_state.get("water_pet_caught", False),
        },
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def _prompt_exit_menu(player: Player, world_state: dict):
    """Blocking exit menu: Continue, Save & Exit, Exit."""
    import msvcrt

    options = ["Continue", "Save & Exit", "Exit"]
    idx = 0

    def draw():
        _clear_console()
        print("Exit Menu")
        print("=" * 20)
        print(f"Area: {world_state.get('name')} | Floor: {world_state.get('dungeon_floor')}")
        print(f"Player: {player.name} | Score: {player.score}")
        print()
        for i, opt in enumerate(options):
            marker = "▶" if i == idx else " "
            print(f"{marker} {opt}")
        print()
        print("Use Up/Down or W/S, Enter to confirm")

    draw()
    while True:
        if msvcrt.kbhit():
            ch = msvcrt.getwch()
            if ch in ('\x00', '\xe0'):
                code = msvcrt.getwch()
                if code == 'H':
                    idx = max(0, idx - 1)
                    draw()
                elif code == 'P':
                    idx = min(len(options) - 1, idx + 1)
                    draw()
            elif ch.lower() in ('w', 's'):
                if ch.lower() == 'w':
                    idx = max(0, idx - 1)
                else:
                    idx = min(len(options) - 1, idx + 1)
                draw()
            elif ch == '\r':
                choice = options[idx]
                if choice == "Continue":
                    return "continue"
                if choice == "Save & Exit":
                    return "save_exit"
                return "exit"
        time.sleep(0.02)


def _prompt_start_menu(save_exists: bool):
    """Startup menu offering New Game, Load Game (if present), Exit."""
    import msvcrt
    options = ['New Game'] + (['Load Game'] if save_exists else []) + ['Exit']
    idx = 0

    def draw():
        _clear_console()
        print(get_text('ui', 'welcome_header'))
        print('=' * 20)
        for i, opt in enumerate(options):
            marker = '▶' if i == idx else ' '
            print(f"{marker} {opt}")
        print('\n' + get_text('ui', 'menu_controls'))

    draw()
    while True:
        if msvcrt.kbhit():
            ch = msvcrt.getwch()
            if ch in ('\x00', '\xe0'):
                code = msvcrt.getwch()
                if code == 'H':
                    idx = max(0, idx - 1)
                    draw()
                elif code == 'P':
                    idx = min(len(options) - 1, idx + 1)
                    draw()
            elif ch.lower() in ('w', 's'):
                if ch.lower() == 'w':
                    idx = max(0, idx - 1)
                else:
                    idx = min(len(options) - 1, idx + 1)
                draw()
            elif ch == '\r':
                return options[idx].lower().replace(' ', '_')
        time.sleep(0.02)


def _prompt_language_menu():
    """Prompt the user to select a language for a new world."""
    import msvcrt
    langs = ['English', 'Deutsch']
    codes = ['en', 'de']
    idx = 0

    def draw():
        _clear_console()
        print('Select Language')
        print('=' * 20)
        for i, name in enumerate(langs):
            marker = '▶' if i == idx else ' '
            print(f"{marker} {name}")
        print('\nUse Up/Down or W/S, Enter to confirm')

    draw()
    while True:
        if msvcrt.kbhit():
            ch = msvcrt.getwch()
            if ch in ('\x00', '\xe0'):
                code = msvcrt.getwch()
                if code == 'H':
                    idx = max(0, idx - 1)
                    draw()
                elif code == 'P':
                    idx = min(len(langs) - 1, idx + 1)
                    draw()
            elif ch.lower() in ('w', 's'):
                if ch.lower() == 'w':
                    idx = max(0, idx - 1)
                else:
                    idx = min(len(langs) - 1, idx + 1)
                draw()
            elif ch == '\r':
                return codes[idx]
        time.sleep(0.02)


def _play_story_intro(world_state):
    """Play the intro story lines once after language selection."""
    import msvcrt

    lang = world_state.get('language', 'en')
    quest_status = world_state.get('quest_status', 'start')
    title = "Prologue" if lang == 'en' else "Prolog"
    prompt = (
        "Press any key to continue..."
        if lang == 'en'
        else "Dr\u00fccke eine beliebige Taste, um fortzufahren..."
    )

    part = 0
    while True:
        key = (lang, 'story', 'intro', part, quest_status)
        line = Translations.get(key)
        if line is None:
            break

        _clear_console()
        print("=" * 60)
        print(title)
        print("=" * 60)
        print()
        print(line)
        print()
        print(prompt)

        while not msvcrt.kbhit():
            time.sleep(0.02)
        msvcrt.getwch()

        part += 1

    world_state['intro_played'] = True


if __name__ == "__main__":
    _clear_console()
    # NPC blink state
    global NPC_BLINK_ON
    NPC_BLINK_ON = False
    last_blink_toggle = time.time()
    blink_interval = 0.5  # seconds
    # Active area for rendering rules
    global ACTIVE_AREA
    ACTIVE_AREA = 'home'

    areas = {
        "home": Home(height=12, width=36),
        "basement": Basement(),
        "city": City(),
        "fire_station": FireStationRoom(height=14, width=30),
        "hospital": HospitalRoom(height=10, width=20),
        "library": LibraryRoom(height=10, width=20),
        "market": MarketRoom(height=10, width=20),
        "city_hall": CityHallRoom(height=10, width=20),
        "dungeon": Dungeon(floor=1, height=18, width=48),
    }

    # Simple NPC registry per area (positions are approximate and should be walkable)
    npc_registry = {
        'city': [NPC('OldMan', 'city', 3, 3, glyph='N')],
        'market': [],
        'home': [NPC('Mother', 'home', 1, 1, glyph='M')],
        'basement': [],
        'fire_station': [NPC('Sam', 'fire_station', 6, 15, glyph='S')],
        'hospital': [],
        'library': [],
        'city_hall': [NPC('Major', 'city_hall', 5, 10, glyph='M', quest='quest_offer')],
        'dungeon': [],
    }

    
    start_choice = _prompt_start_menu(os.path.exists('savegame.json'))
    if start_choice == 'exit':
        _clear_console()
        print(get_text('ui', 'goodbye'))
        sys.stdout.flush()
        raise SystemExit(0)

    player = None
    world_state = None
    if start_choice == 'load_game':
        player, world_state = _load_game('savegame.json', areas)
        if player is None or world_state is None:
            print(get_text('ui', 'load_failed'))
            time.sleep(1.0)


    if world_state is None:
        world_state = {
            "name": "home",
            "structure": areas["home"],
            "dungeon_floor": 1,
            "in_battle": False,
            "in_menu": False,
            "player_pos": None,
            "first_defeat_shown": False,
            "language": "en",
            "quest_status": "start",
            "intro_played": False,
            "npc_registry": npc_registry,
            "active_npcs": [],
            "water_pet_caught": False,
        }
        # Prompt for language selection on new game
        chosen_lang = _prompt_language_menu()
        world_state["language"] = chosen_lang
        if not world_state.get("intro_played"):
            _play_story_intro(world_state)
    if player is None:
        player = Player(name="Player One")

    # Place player marker and position
    if not world_state["player_pos"]:
        spawn_row, spawn_col = _find_spawn_cell(
            world_state["structure"],
            world_state["structure"].get_spawn_position(),
        )
        world_state["player_pos"] = [spawn_row, spawn_col]
    else:
        spawn_row, spawn_col = world_state["player_pos"]
    world_state["structure"]._structure[spawn_row][spawn_col] = PLAYER_CHAR
    player_pos = world_state["player_pos"]
    # Place any NPCs for the current area
    _place_npcs_on_map(world_state)

    running = [True]
    inventory_open = [False]
    needs_redraw = [False]
    render_lock = threading.Lock()
    listener = threading.Thread(
        target=_key_listener,
        args=(
            world_state,
            areas,
            player_pos,
            running,
            player,
            inventory_open,
            needs_redraw,
            render_lock,
        ),
        daemon=True,
    )
    listener.start()
    


    _hide_cursor()
    active_map = world_state["structure"]
    print_full(active_map)
    current_structure = [row.copy() for row in active_map._structure]

    try:
        while running[0]:
            # Toggle NPC blink only when the map is visible (not in menus/dialogs)
            if not inventory_open[0] and not world_state.get("in_battle") and not world_state.get("in_menu"):
                if time.time() - last_blink_toggle >= blink_interval:
                    NPC_BLINK_ON = not NPC_BLINK_ON
                    last_blink_toggle = time.time()
                    _redraw_npcs(world_state["structure"], world_state.get("active_npcs", []))
            if inventory_open[0]:
                time.sleep(0.05)
                continue

            if world_state.get("in_battle"):
                time.sleep(0.05)
                continue

            if world_state.get("in_menu"):
                time.sleep(0.05)
                continue

            active_map = world_state["structure"]
            # ensure NPCs remain visible after redraws
            _place_npcs_on_map(world_state)
            # Move NPCs at an interval
            mv_last = world_state.get('npc_move_last', 0.0)
            mv_interval = world_state.get('npc_move_interval', 0.8)
            if time.time() - mv_last >= mv_interval:
                with render_lock:
                    _move_npcs(world_state, player_pos)
                    world_state['npc_move_last'] = time.time()
            
            # Move enemies toward player in dungeon
            if isinstance(active_map, Dungeon) and active_map.enemies:
                with render_lock:
                    collisions = active_map.move_enemies_toward_player(player_pos)
                    if collisions:
                        # Enemy reached player - trigger battle
                        enemy_coord = collisions[0]
                        enemy = active_map.get_enemy_at(enemy_coord)
                        if enemy:
                            active_pet = player.get_first_living_pet()
                            if active_pet:
                                
                                _set_battle_mode(world_state, True)
                                player_allies = [pet for pet in player.get_pets() if pet is not active_pet]
                                battle_won = _run_battle(active_pet, enemy, world_state=world_state, player_allies=player_allies)
                                if battle_won:
                                    active_map.mark_enemy_defeated(enemy_coord)
                                    needs_redraw[0] = True
                                    _clear_console()
                                    print(f"{enemy.name} defeated! Remaining enemies: {active_map.enemies_remaining}")
                                    
                                    # Check for item drop
                                    dungeon_floor = world_state.get('dungeon_floor', 1)
                                    dropped_item = generate_random_item(dungeon_floor)
                                    if dropped_item:
                                        _add_item_to_inventory(player, dropped_item)
                                        print(f"\n💎 {enemy.name} dropped: {dropped_item}")
                                        print(f"   {dropped_item.description}")
                                    
                                    time.sleep(1.5)
                                else:
                                    _clear_console()
                                    print(f"{active_pet.name} was defeated. Retreating to the city gate.")
                                    time.sleep(1.0)
                                    
                                    # Show tutorial message on first defeat
                                    if not world_state.get("first_defeat_shown", False):
                                        _clear_console()
                                        print("=" * 50)
                                        print("DEFEAT - TUTORIAL")
                                        print("=" * 50)
                                        print()
                                        print("Your pet has been defeated in battle!")
                                        print()
                                        print("TIP: You can heal your pets at the HOSPITAL in the city.")
                                        print("     Walk inside the hospital and press 'E' near the")
                                        print("     medical cross (+) to heal your pets for FREE!")
                                        print()
                                        print("=" * 50)
                                        print("\nPress any key to continue...")
                                        import msvcrt
                                        while not msvcrt.kbhit():
                                            time.sleep(0.02)
                                        msvcrt.getwch()
                                        world_state["first_defeat_shown"] = True
                                    
                                    active_map.restore_cell(player_pos[0], player_pos[1])
                                    _perform_transition(
                                        world_state,
                                        areas,
                                        ("city", "city_dungeon_east"),
                                        player_pos,
                                        needs_redraw,
                                        player,
                                    )
                                _set_battle_mode(world_state, False)
                        needs_redraw[0] = True

            if needs_redraw[0]:
                _hide_cursor()
                with render_lock:
                    # Refresh active_map in case a transition occurred mid-loop
                    active_map = world_state["structure"]
                    print_full(active_map)
                    current_structure = [row.copy() for row in active_map._structure]
                needs_redraw[0] = False
                continue

            if active_map._structure != current_structure:
                with render_lock:
                    update_changes(active_map, current_structure)
                    current_structure = [row.copy() for row in active_map._structure]
            time.sleep(0.1)
    except KeyboardInterrupt:
        running[0] = False
    finally:
        _show_cursor()
        try:
            listener.join(timeout=0.25)
        except Exception:
            pass
        _clear_console()
        print("Thanks for playing!")
        sys.stdout.flush()


