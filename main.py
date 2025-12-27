import os
import random
import threading
import time
import sys
import json
from Home import Home, Basement, City, UTF8, PLAYER_CHAR
from Rooms import FireStationRoom, HospitalRoom, LibraryRoom, MarketRoom, CityHallRoom, Dungeon
from Player import Player


COLOR_RESET = "\x1b[0m"
COLOR_MAP = {
    PLAYER_CHAR: '\x1b[94m◉\x1b[0m',  # bright blue player marker
    '♣': '\x1b[92m♣\x1b[0m',  # green trees
    '🞥': '\x1b[92m🞥\x1b[0m',  # green hospital marker
    'E': '\x1b[91mE\x1b[0m',  # red enemy marker
}

def _set_battle_mode(world_state, enabled):
    world_state["in_battle"] = enabled


def _clear_console():
    os.system('cls' if os.name == 'nt' else 'clear')


def _format_pet_status(pet):
    return f"{pet.name} HP {pet.health}/{pet.max_health} | SH {pet.shield}/{pet.max_shield} | Lv {pet.level}"


def _render_cards(pet):
    cards = pet.get_available_cards()
    if not cards:
        return []
    width = max(len(card.name) for card in cards) + 20
    lines = []
    border = "┌" + "─" * width + "┐"
    lines.append(border)
    for idx, card in enumerate(cards, 1):
        title = f"{idx}. {card.name} [{card.card_type}]"
        # Calculate actual damage/effect for display
        if card.card_type == "attack":
            actual_power = pet.attack_damage
            power_str = f"DMG:{actual_power}"
        elif card.card_type == "special":
            actual_power = card.power
            power_str = f"TRUE_DMG:{actual_power}"
        elif card.card_type == "defense":
            actual_power = max(pet.defense_power, card.power)
            power_str = f"SHIELD:+{actual_power}"
        elif card.card_type == "heal":
            power_str = f"HEAL:+{card.power}"
        else:
            power_str = f"P{card.power}"
        content = f"{title} {power_str}"
        lines.append("│" + content.ljust(width) + "│")
        lines.append("│" + card.description[:width].ljust(width) + "│")
        if idx != len(cards):
            lines.append("├" + "─" * width + "┤")
    lines.append("└" + "─" * width + "┘")
    return lines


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
        elif card.card_type == "special":
            base = card.power
        else:
            return None
        if card.card_type == "special":
            # true damage ignores shield
            blocked = 0
            net = base
        else:
            blocked = min(defender.shield, base)
            net = max(0, base - blocked)
        remain = max(0, defender.health - net)
        return remain, net, blocked

    cards = pet.get_available_cards()
    if not cards:
        return None

    cursor = 0

    def draw_card_menu():
        _clear_console()
        print("Dungeon Battle - Select Your Card")
        print("=" * 50)
        print(_format_pet_status(pet))
        if enemy_pet:
            print(_format_pet_status(enemy_pet))
        print()

        for idx, card in enumerate(cards, 1):
            marker = "▶" if idx - 1 == cursor else " "
            print(f"{marker} {idx}. {card.name} [{card.card_type}]")
            if card.card_type == "attack":
                print(f"    DMG: {pet.attack_damage}")
            elif card.card_type == "special":
                print(f"    TRUE_DMG: {card.power}")
            elif card.card_type == "defense":
                print(f"    SHIELD: +{max(pet.defense_power, card.power)}")
            elif card.card_type == "heal":
                print(f"    HEAL: +{card.power}")
            print(f"    {card.description}")

            if idx - 1 == cursor and enemy_pet and card.card_type in ("attack", "special"):
                remain, dmg, blocked = _predict_enemy_after(pet, enemy_pet, card)
                if card.card_type == "special":
                    print(f"    → After use: Enemy {remain}/{enemy_pet.max_health} (true dmg {dmg}, ignores shield)")
                else:
                    print(f"    → After use: Enemy {remain}/{enemy_pet.max_health} (dmg {dmg}, blocked {blocked})")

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
                return cards[cursor]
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
            shield_gain = max(enemy_pet.defense_power, card.power)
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
        score = _evaluate_card_choice(player_pet, enemy_pet, card)
        if score > best_score:
            best_score = score
            best_card = card
    
    return best_card if best_card else random.choice(cards)


def _apply_card_effect(attacker, defender, card):
    action = card.card_type if card else "attack"
    name = card.name if card else "Basic Attack"
    if action == "attack":
        # Regular attacks use attacker's attack damage stat
        base_damage = attacker.attack_damage if card else 3
        blocked = min(defender.shield, base_damage)
        if blocked:
            defender.shield -= blocked
        net_damage = max(0, base_damage - blocked)
        defender.take_damage(net_damage)
        return f"{attacker.name} uses {name} for {net_damage} damage (blocked {blocked})."
    if action == "special":
        # Special cards use card power as true damage and IGNORE shield
        base_damage = card.power if card else 10
        defender.take_damage(base_damage)
        return f"{attacker.name} uses {name} for {base_damage} true damage (ignores shield)!"
    if action == "defense":
        gain = max(attacker.defense_power, card.power if card else 0)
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


def _run_battle(player_pet, enemy_pet, world_state=None):
    player_pet.shield = min(player_pet.shield, player_pet.max_shield)
    enemy_pet.shield = min(enemy_pet.shield, enemy_pet.max_shield)

    while player_pet.is_alive() and enemy_pet.is_alive():
        _clear_console()
        print("Dungeon Battle")
        print("=" * 40)
        print(_format_pet_status(player_pet))
        print(_format_pet_status(enemy_pet))
        print()
        for line in _render_cards(player_pet):
            print(line)
        print("(Press Enter for a basic attack)")

        player_card = _prompt_player_card(player_pet, enemy_pet)
        summary = _apply_card_effect(player_pet, enemy_pet, player_card)
        _animate_action(summary)
        if not enemy_pet.is_alive():
            break

        time.sleep(0.4)
        enemy_card = _choose_enemy_card(player_pet, enemy_pet)
        enemy_name = enemy_card.name if enemy_card else "Basic Attack"
        _animate_action(f"{enemy_pet.name} prepares {enemy_name}...")
        enemy_summary = _apply_card_effect(enemy_pet, player_pet, enemy_card)
        _animate_action(enemy_summary)
        if not player_pet.is_alive():
            break

        input("Press Enter to continue the fight...")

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
        print("You need a healthy pet spirit to fight.")
        time.sleep(1.2)
        with render_lock:
            structure.restore_cell(player_pos[0], player_pos[1])
            player_pos[0], player_pos[1] = prev_pos
            structure._structure[player_pos[0]][player_pos[1]] = PLAYER_CHAR
        redraw_flag[0] = True
        return

    _set_battle_mode(world_state, True)
    battle_won = _run_battle(active_pet, enemy, world_state=world_state)
    if battle_won:
        structure.mark_enemy_defeated((player_pos[0], player_pos[1]))
        redraw_flag[0] = True
        _clear_console()
        print(f"{enemy.name} defeated! Remaining enemies: {structure.enemies_remaining}")
        time.sleep(0.8)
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
        
        with render_lock:
            structure.restore_cell(player_pos[0], player_pos[1])
        _perform_transition(
            world_state,
            areas,
            ("city", "city_dungeon_east"),
            player_pos,
            redraw_flag,
        )
    _set_battle_mode(world_state, False)



def _open_hospital_healing_menu(player, world_state):
    """Hospital healing menu - select a pet to heal for free."""
    import msvcrt
    from PetSpirit import PetSpirit
    
    pets = [p for p in player.get_pets() if isinstance(p, PetSpirit)]
    if not pets:
        _clear_console()
        print("Hospital Healing")
        print("=" * 40)
        print("You have no pets to heal.")
        print("\nPress any key to continue...")
        while not msvcrt.kbhit():
            time.sleep(0.02)
        msvcrt.getwch()
        return
    
    cursor = 0
    
    def draw_menu():
        _clear_console()
        print("Hospital Healing - Select Pet to Heal")
        print("=" * 40)
        print("All healing is FREE at the hospital!")
        print()
        
        for idx, pet in enumerate(pets):
            marker = "▶" if idx == cursor else " "
            status = "FULL HP" if pet.health >= pet.max_health else f"{pet.health}/{pet.max_health} HP"
            print(f"{marker} {idx + 1}. {pet.name} - {status}")
            if pet.health >= pet.max_health:
                print(f"     Already at full health!")
            else:
                heal_amount = pet.max_health - pet.health
                print(f"     Will heal +{heal_amount} HP")
        
        print()
        print("Arrow keys/W/S to navigate, Enter to heal, ESC to cancel")
    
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
                    print(f"{selected_pet.name} is already at full health!")
                    time.sleep(1.0)
                    draw_menu()
                else:
                    old_health = selected_pet.health
                    selected_pet.health = selected_pet.max_health
                    selected_pet.shield = 0  # Reset shield
                    _clear_console()
                    print(f"\n{selected_pet.name} has been fully healed!")
                    print(f"HP: {old_health} → {selected_pet.health}")
                    print("\nPress any key to continue...")
                    while not msvcrt.kbhit():
                        time.sleep(0.02)
                    msvcrt.getwch()
                    return
            elif ch == '\x1b':  # ESC
                return
        time.sleep(0.05)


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
                    pass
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
                
                # If standing near the chest in the basement, open inventory
                # with an extra 5x5 storage grid. Otherwise attempt transitions.
                opened_for_chest = False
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
                    destination = _resolve_transition(structure, player_pos)
                    if destination:
                        with render_lock:
                            _perform_transition(
                                world_state,
                                areas,
                                destination,
                                player_pos,
                                redraw_flag,
                            )
        time.sleep(0.02)
    
    # end of _key_listener
# Referenz (".\.specstory\history\2025-11-18_16-56Z-key-press-detection-for-player-movement-in-game.md")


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


def _perform_transition(world_state, areas, destination_info, player_pos, redraw_flag):
    current_structure = world_state["structure"]
    current_structure.restore_cell(player_pos[0], player_pos[1])

    destination_name, entry_key = destination_info
    # Special handling for dungeon floors: generate or advance floors as needed
    if destination_name == "dungeon":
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
    import msvcrt

    inventory_flag[0] = True
    _clear_console()
    player.open_inventory()
    print("\nPress Esc to return to the game...")

    while True:
        if msvcrt.kbhit():
            key = msvcrt.getwch()
            if key == '\u001b':
                break
        time.sleep(0.02)

    _clear_console()
    inventory_flag[0] = False
    redraw_flag[0] = True


def _open_inventory_with_extra(player: Player, inventory_flag, redraw_flag, structure, extra=(5, 5)):
    """Interactive inventory + chest UI allowing swapping between player and chest.

    Navigation: arrow keys or WASD. Enter selects a slot; selecting two slots
    swaps their contents. Esc closes the UI. The chest contents are read from
    `structure._chest_contents` and written back on swap.
    """
    import msvcrt

    inventory_flag[0] = True
    # convenience aliases
    p = player
    chest = getattr(structure, "_chest_contents", None)
    if chest is None:
        # initialize if missing
        chest = ["Empty"] * (extra[0] * extra[1])
        setattr(structure, "_chest_contents", chest)

    # prepare player item list (ensure fixed size)
    P_COLS = 5  # Reduced from 10
    P_ROWS = 2  # Reduced from 4
    P_SLOTS = P_ROWS * P_COLS
    if len(p._item_inventory) < P_SLOTS:
        p._item_inventory.extend(["Empty"] * (P_SLOTS - len(p._item_inventory)))
    else:
        p._item_inventory = p._item_inventory[:P_SLOTS]

    C_ROWS, C_COLS = 3, 3  # Reduced from 5x5
    C_SLOTS = C_ROWS * C_COLS
    if len(chest) < C_SLOTS:
        chest.extend(["Empty"] * (C_SLOTS - len(chest)))
    else:
        chest = chest[:C_SLOTS]
        structure._chest_contents = chest

    # Prepare pet inventory (2x2)
    PET_COLS = 2
    PET_ROWS = 2
    PET_SLOTS = PET_ROWS * PET_COLS
    if len(p._pet_inventory) < PET_SLOTS:
        p._pet_inventory.extend(["Empty"] * (PET_SLOTS - len(p._pet_inventory)))
    else:
        p._pet_inventory = p._pet_inventory[:PET_SLOTS]

    selected = None  # (area, idx)
    area = "chest"  # Start in chest
    cursor_idx = 0

    def draw_ui():
        _clear_console()
        # build player grid lines
        prepared_player = [str(x) for x in p._item_inventory]
        prepared_pets = [str(x) for x in p._pet_inventory]
        prepared_chest = [str(x) for x in chest]
        
        # Use consistent slot width
        slot_w = Player._determine_slot_width(prepared_player + prepared_pets + prepared_chest)

        vertical = UTF8["vertical_line"]

        # Build Items grid
        item_lines = []
        item_top = f"{UTF8['top_left_corner']}{UTF8['horizontal_line'] * (P_COLS * (slot_w + 2) + (P_COLS - 1))}{UTF8['top_right_corner']}"
        item_lines.append("Items".center(len(item_top)))
        item_lines.append(item_top)
        for r in range(P_ROWS):
            slots = []
            for c in range(P_COLS):
                idx = r * P_COLS + c
                label = prepared_player[idx]
                is_cursor = (area == "items" and cursor_idx == idx)
                is_selected = (selected is not None and selected[0] == "items" and selected[1] == idx)
                marker_l = ' ' if not is_cursor and not is_selected else ('>' if is_cursor else '*')
                marker_r = ' ' if not is_cursor and not is_selected else ('<' if is_cursor else '*')
                inner_w = slot_w - 2
                text = label[:inner_w].center(inner_w)
                content = f"{marker_l}{text}{marker_r}"
                slots.append(f" {content} ")
            item_lines.append(vertical + vertical.join(slots) + vertical)
        item_bottom = f"{UTF8['bottom_left_corner']}{UTF8['horizontal_line'] * (P_COLS * (slot_w + 2) + (P_COLS - 1))}{UTF8['bottom_right_corner']}"
        item_lines.append(item_bottom)

        # Build Pets grid
        pet_lines = []
        pet_top = f"{UTF8['top_left_corner']}{UTF8['horizontal_line'] * (PET_COLS * (slot_w + 2) + (PET_COLS - 1))}{UTF8['top_right_corner']}"
        pet_lines.append("Pets".center(len(pet_top)))
        pet_lines.append(pet_top)
        for r in range(PET_ROWS):
            slots = []
            for c in range(PET_COLS):
                idx = r * PET_COLS + c
                label = prepared_pets[idx]
                is_cursor = (area == "pets" and cursor_idx == idx)
                is_selected = (selected is not None and selected[0] == "pets" and selected[1] == idx)
                marker_l = ' ' if not is_cursor and not is_selected else ('>' if is_cursor else '*')
                marker_r = ' ' if not is_cursor and not is_selected else ('<' if is_cursor else '*')
                inner_w = slot_w - 2
                text = label[:inner_w].center(inner_w)
                content = f"{marker_l}{text}{marker_r}"
                slots.append(f" {content} ")
            pet_lines.append(vertical + vertical.join(slots) + vertical)
        pet_bottom = f"{UTF8['bottom_left_corner']}{UTF8['horizontal_line'] * (PET_COLS * (slot_w + 2) + (PET_COLS - 1))}{UTF8['bottom_right_corner']}"
        pet_lines.append(pet_bottom)

        # Build Chest grid
        chest_lines = []
        chest_top = f"{UTF8['top_left_corner']}{UTF8['horizontal_line'] * (C_COLS * (slot_w + 2) + (C_COLS - 1))}{UTF8['top_right_corner']}"
        chest_lines.append("Chest".center(len(chest_top)))
        chest_lines.append(chest_top)
        for r in range(C_ROWS):
            slots = []
            for c in range(C_COLS):
                idx = r * C_COLS + c
                label = prepared_chest[idx]
                is_cursor = (area == "chest" and cursor_idx == idx)
                is_selected = (selected is not None and selected[0] == "chest" and selected[1] == idx)
                marker_l = ' ' if not is_cursor and not is_selected else ('>' if is_cursor else '*')
                marker_r = ' ' if not is_cursor and not is_selected else ('<' if is_cursor else '*')
                inner_w = slot_w - 2
                text = label[:inner_w].center(inner_w)
                content = f"{marker_l}{text}{marker_r}"
                slots.append(f" {content} ")
            chest_lines.append(vertical + vertical.join(slots) + vertical)
        chest_bottom = f"{UTF8['bottom_left_corner']}{UTF8['horizontal_line'] * (C_COLS * (slot_w + 2) + (C_COLS - 1))}{UTF8['bottom_right_corner']}"
        chest_lines.append(chest_bottom)

        # Print combined layout: chest on left, items+pets on right
        # Chest on the left
        for ln in chest_lines:
            print(ln)
        
        print()
        
        # Items and Pets on the rightww
        for ln in item_lines:
            print(ln)
        print()
        for ln in pet_lines:
            print(ln)

        print()
        print("Navigate: arrows / WASD. Enter: select/swap. Esc: close.")
        if selected:
            print(f"Selected: {selected[0]} slot {selected[1]}")

    draw_ui()

    while True:
        if msvcrt.kbhit():
            ch = msvcrt.getwch()
            if ch in ('\x00', '\xe0'):
                # special key (arrows)
                code = msvcrt.getwch()
                if code == 'H':  # up
                    if area == 'chest':
                        row = cursor_idx // C_COLS
                        col = cursor_idx % C_COLS
                        row = max(0, row - 1)
                        cursor_idx = row * C_COLS + min(col, C_COLS - 1)
                    elif area == 'items':
                        row = cursor_idx // P_COLS
                        col = cursor_idx % P_COLS
                        if row == 0:
                            # Move up into the chest when leaving the top item row.
                            area = 'chest'
                            row = C_ROWS - 1
                            cursor_idx = row * C_COLS + min(col, C_COLS - 1)
                        else:
                            row = max(0, row - 1)
                            cursor_idx = row * P_COLS + min(col, P_COLS - 1)
                    elif area == 'pets':
                        row = cursor_idx // PET_COLS
                        col = cursor_idx % PET_COLS
                        if row == 0:
                            # Move up into the items grid from the top pet row.
                            area = 'items'
                            row = P_ROWS - 1
                            cursor_idx = row * P_COLS + min(col, P_COLS - 1)
                        else:
                            row = max(0, row - 1)
                            cursor_idx = row * PET_COLS + min(col, PET_COLS - 1)
                elif code == 'P':  # down
                    if area == 'chest':
                        row = cursor_idx // C_COLS
                        col = cursor_idx % C_COLS
                        if row == C_ROWS - 1:
                            # Jump straight into the items grid by moving down from the chest.
                            area = 'items'
                            row = 0
                            cursor_idx = row * P_COLS + min(col, P_COLS - 1)
                        else:
                            row = min(C_ROWS - 1, row + 1)
                            cursor_idx = row * C_COLS + min(col, C_COLS - 1)
                    elif area == 'items':
                        row = cursor_idx // P_COLS
                        col = cursor_idx % P_COLS
                        if row == P_ROWS - 1:
                            # Move down into pets from the bottom item row.
                            area = 'pets'
                            row = 0
                            cursor_idx = row * PET_COLS + min(col, PET_COLS - 1)
                        else:
                            row = min(P_ROWS - 1, row + 1)
                            cursor_idx = row * P_COLS + min(col, P_COLS - 1)
                    elif area == 'pets':
                        row = cursor_idx // PET_COLS
                        col = cursor_idx % PET_COLS
                        row = min(PET_ROWS - 1, row + 1)
                        cursor_idx = row * PET_COLS + min(col, PET_COLS - 1)
                elif code == 'K':  # left
                    if area == 'chest':
                        if cursor_idx % C_COLS > 0:
                            cursor_idx -= 1
                        else:
                            area = 'pets'
                            cursor_idx = 0
                    elif area == 'items':
                        if cursor_idx % P_COLS > 0:
                            cursor_idx -= 1
                        else:
                            area = 'chest'
                            cursor_idx = 0
                    elif area == 'pets':
                        if cursor_idx % PET_COLS > 0:
                            cursor_idx -= 1
                        else:
                            area = 'items'
                            cursor_idx = 0
                elif code == 'M':  # right
                    if area == 'chest':
                        if cursor_idx % C_COLS < C_COLS - 1:
                            cursor_idx += 1
                        else:
                            area = 'items'
                            cursor_idx = 0
                    elif area == 'items':
                        if cursor_idx % P_COLS < P_COLS - 1:
                            cursor_idx += 1
                        else:
                            area = 'pets'
                            cursor_idx = 0
                    elif area == 'pets':
                        if cursor_idx % PET_COLS < PET_COLS - 1:
                            cursor_idx += 1
                        else:
                            area = 'chest'
                            cursor_idx = 0
            else:
                # normal keys
                if ch.lower() in ('w', 'a', 's', 'd'):
                    if ch.lower() == 'w':
                        # up
                        if area == 'chest':
                            row = cursor_idx // C_COLS
                            col = cursor_idx % C_COLS
                            row = max(0, row - 1)
                            cursor_idx = row * C_COLS + min(col, C_COLS - 1)
                        elif area == 'items':
                            row = cursor_idx // P_COLS
                            col = cursor_idx % P_COLS
                            if row == 0:
                                area = 'chest'
                                row = C_ROWS - 1
                                cursor_idx = row * C_COLS + min(col, C_COLS - 1)
                            else:
                                row = max(0, row - 1)
                                cursor_idx = row * P_COLS + min(col, P_COLS - 1)
                        elif area == 'pets':
                            row = cursor_idx // PET_COLS
                            col = cursor_idx % PET_COLS
                            if row == 0:
                                area = 'items'
                                row = P_ROWS - 1
                                cursor_idx = row * P_COLS + min(col, P_COLS - 1)
                            else:
                                row = max(0, row - 1)
                                cursor_idx = row * PET_COLS + min(col, PET_COLS - 1)
                    if ch.lower() == 's':
                        if area == 'chest':
                            row = cursor_idx // C_COLS
                            col = cursor_idx % C_COLS
                            if row == C_ROWS - 1:
                                area = 'items'
                                row = 0
                                cursor_idx = row * P_COLS + min(col, P_COLS - 1)
                            else:
                                row = min(C_ROWS - 1, row + 1)
                                cursor_idx = row * C_COLS + min(col, C_COLS - 1)
                        elif area == 'items':
                            row = cursor_idx // P_COLS
                            col = cursor_idx % P_COLS
                            if row == P_ROWS - 1:
                                area = 'pets'
                                row = 0
                                cursor_idx = row * PET_COLS + min(col, PET_COLS - 1)
                            else:
                                row = min(P_ROWS - 1, row + 1)
                                cursor_idx = row * P_COLS + min(col, P_COLS - 1)
                        elif area == 'pets':
                            row = cursor_idx // PET_COLS
                            col = cursor_idx % PET_COLS
                            row = min(PET_ROWS - 1, row + 1)
                            cursor_idx = row * PET_COLS + min(col, PET_COLS - 1)
                    if ch.lower() == 'a':
                        if area == 'chest':
                            if cursor_idx % C_COLS > 0:
                                cursor_idx -= 1
                            else:
                                area = 'pets'
                                cursor_idx = 0
                        elif area == 'items':
                            if cursor_idx % P_COLS > 0:
                                cursor_idx -= 1
                            else:
                                area = 'chest'
                                cursor_idx = 0
                        elif area == 'pets':
                            if cursor_idx % PET_COLS > 0:
                                cursor_idx -= 1
                            else:
                                area = 'items'
                                cursor_idx = 0
                    if ch.lower() == 'd':
                        if area == 'chest':
                            if cursor_idx % C_COLS < C_COLS - 1:
                                cursor_idx += 1
                            else:
                                area = 'items'
                                cursor_idx = 0
                        elif area == 'items':
                            if cursor_idx % P_COLS < P_COLS - 1:
                                cursor_idx += 1
                            else:
                                area = 'pets'
                                cursor_idx = 0
                        elif area == 'pets':
                            if cursor_idx % PET_COLS < PET_COLS - 1:
                                cursor_idx += 1
                            else:
                                area = 'chest'
                                cursor_idx = 0
                elif ch == '\r':
                    # Enter: select or swap
                    if selected is None:
                        selected = (area, cursor_idx)
                    else:
                        # perform swap between selected and current
                        sa, si = selected
                        ca, ci = area, cursor_idx
                        
                        # Import PetSpirit to check instance type
                        from PetSpirit import PetSpirit
                        
                        # helper to get/set items
                        def get_item(a, i):
                            if a == 'items':
                                return p._item_inventory[i]
                            elif a == 'pets':
                                return p._pet_inventory[i]
                            else:  # chest
                                return chest[i]
                        
                        def set_item(a, i, val):
                            if a == 'items':
                                p._item_inventory[i] = val
                            elif a == 'pets':
                                p._pet_inventory[i] = val
                            else:  # chest
                                chest[i] = val

                        a_item = get_item(sa, si)
                        b_item = get_item(ca, ci)
                        
                        # Perform the swap
                        set_item(sa, si, b_item)
                        set_item(ca, ci, a_item)
                        
                        selected = None
                        # persist chest back to structure
                        structure._chest_contents = chest
                elif ch == '\x1b':
                    # Esc -> close
                    break
            draw_ui()
        time.sleep(0.02)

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
    return COLOR_MAP.get(char, char)
# Referenz (".\.specstory\history\2025-11-18_16-56Z-key-press-detection-for-player-movement-in-game.md")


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
        player._item_inventory = pinfo.get('items', [])
        # Normalize item inventory to list of strings for consistency in UI
        player._item_inventory = [str(x) for x in player._item_inventory]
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
                cards = pd.get('cards', {})
                for ctype, cinfo in cards.items():
                    if cinfo:
                        pet.add_card(ctype, Card(cinfo['name'], cinfo['type'], cinfo['power'], cinfo.get('description', '')))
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
        }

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
        }

    def serialize_pet(p):
        if not isinstance(p, PetSpirit):
            return str(p)
        return {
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

    data = {
        "player": {
            "name": player.name,
            "score": player.score,
            "items": [str(x) for x in getattr(player, "_item_inventory", [])],
            "pets": [serialize_pet(x) for x in getattr(player, "_pet_inventory", [])],
        },
        "world": {
            "area": world_state.get("name"),
            "dungeon_floor": world_state.get("dungeon_floor"),
            "player_pos": world_state.get("player_pos"),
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
        print('Welcome')
        print('=' * 20)
        for i, opt in enumerate(options):
            marker = '▶' if i == idx else ' '
            print(f"{marker} {opt}")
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


if __name__ == "__main__":
    _clear_console()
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

    
    start_choice = _prompt_start_menu(os.path.exists('savegame.json'))
    if start_choice == 'exit':
        _clear_console()
        print('Goodbye!')
        sys.stdout.flush()
        raise SystemExit(0)

    player = None
    world_state = None
    if start_choice == 'load_game':
        player, world_state = _load_game('savegame.json', areas)
        if player is None or world_state is None:
            print('Load failed or save missing. Starting new game...')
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
        }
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
                                battle_won = _run_battle(active_pet, enemy, world_state=world_state)
                                if battle_won:
                                    active_map.mark_enemy_defeated(enemy_coord)
                                    redraw_flag[0] = True
                                    _clear_console()
                                    print(f"{enemy.name} defeated! Remaining enemies: {active_map.enemies_remaining}")
                                    time.sleep(0.8)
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
                                    )
                                _set_battle_mode(world_state, False)
                        needs_redraw[0] = True

            if needs_redraw[0]:
                _hide_cursor()
                with render_lock:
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


