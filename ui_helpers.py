# UI Helpers Module
# Contains display, rendering, and animation functions

import os
import sys
import time
import math
from translations import get_text


def clear_console():
    """Clear the console screen."""
    os.system('cls' if os.name == 'nt' else 'clear')


def format_pet_status(pet):
    """Format a single-line status display for a pet."""
    return (
        f"{pet.name} HP {pet.health}/{pet.max_health} | SH {pet.shield}/{pet.max_shield} "
        f"| DEF {getattr(pet, 'defense_power', 0)}% | Lv {pet.level}"
    )


def format_pet_details(pet):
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


def render_cards(pet):
    """Render a formatted display of all available cards for a pet."""
    from battle_system import get_cooldown
    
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
            # Attack damage includes level scaling (same as in apply_card_effect)
            actual_power = pet.attack_damage + max(0, pet.level // 2)
            power_str = f"DMG:{actual_power}"
        elif card.card_type == "special":
            if effect == "team_heal":
                # Team heal scales with pet max HP and level
                actual_heal = card.power + int(pet.max_health * 0.05) + max(0, pet.level // 3)
                power_str = f"HEAL:+{actual_heal} (team)"
            elif effect == "cleanse":
                # Cleanse heal scales slightly with max HP and level
                cleanse_heal = card.power + int(pet.max_health * 0.04) + max(0, pet.level // 3)
                power_str = f"Cleanse + HEAL:+{cleanse_heal}"
            elif effect in ("defense_shield", "earth_defense", "fortify"):
                # Defense/shield includes defense bonus
                bonus_def = max(3, card.power // 3)
                power_str = f"SHIELD:+{card.power} DEF:+{bonus_def}%"
            elif effect == "shield_regrow":
                # Show max shield value
                power_str = f"Restore SHIELD to +{pet.max_shield}"
            elif effect == "poison_no_cd":
                # Poison scales with attacker's attack damage, stacks indefinitely
                poison_per_stack = card.power + max(0, pet.attack_damage // 5)
                power_str = f"POISON:+{poison_per_stack}/stack (no CD, stackable)"
            else:
                # True damage (includes pet attack bonus - same as in apply_card_effect)
                actual_power = card.power + max(0, pet.attack_damage // 4)
                power_str = f"TRUE_DMG:{actual_power}"
        elif card.card_type == "defense":
            # Defense bonus based on defense power stat
            defense_bonus = max(1, pet.defense_power // 3)
            if effect == "defense_shield":
                # Actual bonus_def with diminishing returns: max(1, max(3, gain // 3) - (current_def // 15))
                actual_gain = card.power  # gain in defense_shield effect
                diminishing = (pet.defense_power // 15)
                bonus_def = max(1, max(3, actual_gain // 3) - diminishing)
                power_str = f"SHIELD:+{card.power} DEF:+{bonus_def}% (capped at 50%)"
            else:
                # Total shield = card power + defense power bonus
                total_shield = card.power + defense_bonus
                power_str = f"SHIELD:+{total_shield} (base DEF:{pet.defense_power}%)"
        elif card.card_type == "heal":
            if effect == "cleanse":
                # Cleanse heal scales slightly with max HP and level
                cleanse_heal = card.power + int(pet.max_health * 0.04) + max(0, pet.level // 3)
                power_str = f"Cleanse + HEAL:+{cleanse_heal}"
            else:
                # Normal heal scales with pet max HP and level
                actual_heal = card.power + int(pet.max_health * 0.08) + max(0, pet.level // 2)
                power_str = f"HEAL:+{actual_heal}"
        else:
            power_str = f"P{card.power}"
        content = f"{title_disp} {power_str}"
        lines.append("│" + content.ljust(width) + "│")
        lines.append("│" + card.description[:width].ljust(width) + "│")
        if idx != len(cards):
            lines.append("├" + "─" * width + "┤")
    lines.append("└" + "─" * width + "┘")
    return lines


def animate_action(text, delay=0.02):
    """Display an animated action bar with text."""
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


def move_cursor(row: int, col: int):
    """Move console cursor to specified position (1-based)."""
    sys.stdout.write(f"\x1b[{row};{col}H")


def hide_cursor():
    """Hide the console cursor."""
    sys.stdout.write('\x1b[?25l')


def show_cursor():
    """Show the console cursor."""
    sys.stdout.write('\x1b[?25h')


def render_char(char, active_area='home'):
    """Render a character with appropriate colors."""
    COLOR_MAP = {
        '◉': '\x1b[94m◉\x1b[0m',  # bright blue player marker
        '♣': '\x1b[92m♣\x1b[0m',  # green trees
        '🞥': '\x1b[92m🞥\x1b[0m',  # green hospital marker
        'E': '\x1b[91mE\x1b[0m' if active_area == 'dungeon' else 'E',  # red enemy in dungeon
        'N': 'N',  # default NPC marker
        'M': 'M',  # Mother NPC marker
    }
    return COLOR_MAP.get(char, char)


def print_full(structure, active_area='home'):
    """Clear screen and print full structure with header."""
    sys.stdout.write('\x1b[2J')
    sys.stdout.write('\x1b[H')
    sys.stdout.write(f"{structure.name}\n")
    for row in structure._structure:
        rendered = ''.join(render_char(ch, active_area) for ch in row)
        sys.stdout.write(rendered + '\n')
    sys.stdout.flush()


def update_changes(structure, prev_structure, active_area='home'):
    """Only write characters that changed since prev_structure."""
    row_offset = 1  # account for header line that sits above the grid
    for i, (prev_row, new_row) in enumerate(zip(prev_structure, structure._structure)):
        for j, (pc, nc) in enumerate(zip(prev_row, new_row)):
            if pc != nc:
                move_cursor(i + 1 + row_offset, j + 1)
                sys.stdout.write(render_char(nc, active_area))
    sys.stdout.flush()


def redraw_npcs(structure, npcs, blink_on=False):
    """Force redraw of NPC cells to show blink without full screen refresh."""
    row_offset = 1  # account for header line
    for npc in npcs:
        try:
            move_cursor(npc.row + 1 + row_offset, npc.col + 1)
            glyph = getattr(npc, 'glyph', 'N')
            if blink_on:
                sys.stdout.write(f"\x1b[5m{glyph}\x1b[0m")
            else:
                sys.stdout.write(glyph)
        except Exception:
            continue
    sys.stdout.flush()


def calculate_card_info(pet, card):
    """Calculate and return info string for a card based on type and effect."""
    eff = getattr(card, "effect", None)
    lines = []
    
    if card.card_type == "attack":
        actual_dmg = pet.attack_damage + max(0, pet.level // 2)
        lines.append(f"    DMG: {actual_dmg}")
    
    elif card.card_type == "special":
        if eff == "team_heal":
            heal_amount = card.power + int(pet.max_health * 0.05) + max(0, pet.level // 3)
            lines.append(f"    {get_text('battle', 'heal')}: +{heal_amount} (team)")
        elif eff == "cleanse":
            cleanse_heal = card.power + int(pet.max_health * 0.04) + max(0, pet.level // 3)
            lines.append(f"    Cleanse + {get_text('battle', 'heal')}: +{cleanse_heal}")
        elif eff in ("defense_shield", "earth_defense", "fortify"):
            bonus_def = max(3, card.power // 3)
            lines.append(f"    SHIELD: +{card.power} DEF: +{bonus_def}%")
        elif eff == "shield_regrow":
            lines.append(f"    Restore SHIELD to baseline (+{pet.max_shield})")
        elif eff == "poison_no_cd":
            poison_per_stack = card.power + max(0, pet.attack_damage // 5)
            lines.append(f"    Apply poison stack (+{poison_per_stack} dmg/turn, no cooldown, stackable)")
        else:
            true_dmg = card.power + max(0, pet.attack_damage // 4)
            lines.append(f"    TRUE_DMG: {true_dmg}")
    
    elif card.card_type == "defense":
        defense_bonus = max(1, pet.defense_power // 3)
        if eff == "defense_shield":
            actual_gain = card.power
            diminishing = (pet.defense_power // 15)
            bonus_def = max(1, max(3, actual_gain // 3) - diminishing)
            total_shield = card.power + defense_bonus
            lines.append(f"    SHIELD: +{total_shield} DEF: +{bonus_def}% (with diminishing returns, capped at 50%)")
        else:
            total_shield = card.power + defense_bonus
            lines.append(f"    SHIELD: +{total_shield} (base: {card.power} + DEF:{pet.defense_power}%)")
    
    elif card.card_type == "heal":
        if eff == "cleanse":
            cleanse_heal = card.power + int(pet.max_health * 0.04) + max(0, pet.level // 3)
            lines.append(f"    Cleanse + {get_text('battle', 'heal')}: +{cleanse_heal}")
        else:
            actual_heal = card.power + int(pet.max_health * 0.08) + max(0, pet.level // 2)
            lines.append(f"    {get_text('battle', 'heal')}: +{actual_heal}")
    
    lines.append(f"    {card.description}")
    return lines


def format_damage_preview(pet, enemy_pet, card, remain, dmg, blocked):
    """Format damage preview text for a card selection."""
    eff = getattr(card, "effect", None)
    is_damage_special = eff is None
    
    if card.card_type == "special" or is_damage_special:
        if card.card_type == "special":
            return get_text('battle', 'after_use_true').format(remain, enemy_pet.max_health, dmg)
        else:
            base_dmg = pet.attack_damage + max(0, pet.level // 2)
            defense_pct = max(0, min(100, getattr(enemy_pet, "defense_power", 0)))
            text = f"Base DMG: {base_dmg} | Enemy DEF: {defense_pct}% | Actual DMG: {dmg} | Blocked by SHIELD: {blocked}"
            text += "\n    " + get_text('battle', 'after_use_normal').format(remain, enemy_pet.max_health, dmg, blocked)
            return text
    return ""
