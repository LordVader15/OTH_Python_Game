import os
import threading
import time
import sys
from Home import Home, Basement, City, UTF8
from Rooms import FireStationRoom, HospitalRoom, LibraryRoom, MarketRoom, CityHallRoom, Dungeon
from Player import Player


COLOR_RESET = "\x1b[0m"
PLAYER_CHAR = '◉'
COLOR_MAP = {
    PLAYER_CHAR: '\x1b[94m◉\x1b[0m',  # bright blue player marker
    '♣': '\x1b[92m♣\x1b[0m',  # green trees
    '🞥': '\x1b[92m🞥\x1b[0m',  # green hospital marker
}


def _clear_console():
    os.system('cls' if os.name == 'nt' else 'clear')



def _key_listener(world_state, areas, player_pos, running_flag, player, inventory_flag, redraw_flag):
    import msvcrt
    while running_flag[0]:
        if msvcrt.kbhit():
            keyboard = msvcrt.getwch()
            if not keyboard:
                continue
            
            if keyboard.lower() == 'w':
                structure = world_state["structure"]
                y, x = player_pos[0], player_pos[1]
                target_y = y - 1
                if y > 1 and structure.is_walkable(target_y, x):
                    structure.restore_cell(y, x)
                    player_pos[0] = target_y
                    structure._structure[target_y][x] = PLAYER_CHAR
                    
            elif keyboard.lower() == 's':
                structure = world_state["structure"]
                y, x = player_pos[0], player_pos[1]
                target_y = y + 1
                if y < structure.height - 2 and structure.is_walkable(target_y, x):
                    structure.restore_cell(y, x)
                    player_pos[0] = target_y
                    structure._structure[target_y][x] = PLAYER_CHAR

            elif keyboard.lower() == 'a':
                structure = world_state["structure"]
                y, x = player_pos[0], player_pos[1]
                target_x = x - 1
                if x > 1 and structure.is_walkable(y, target_x):
                    structure.restore_cell(y, x)
                    player_pos[1] = target_x
                    structure._structure[y][target_x] = PLAYER_CHAR

            elif keyboard.lower() == 'd':
                structure = world_state["structure"]
                y, x = player_pos[0], player_pos[1]
                target_x = x + 1
                if x < structure.width - 2 and structure.is_walkable(y, target_x):
                    structure.restore_cell(y, x)
                    player_pos[1] = target_x
                    structure._structure[y][target_x] = PLAYER_CHAR

            elif keyboard.lower() == 'q':
                running_flag[0] = False
                break
            elif keyboard.lower() == 'i' and not inventory_flag[0]:
                _open_inventory_screen(player, inventory_flag, redraw_flag)
            elif keyboard.lower() == 'e':
                structure = world_state["structure"]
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

    world_state = {
        "name": "home",
        "structure": areas["home"],
        "dungeon_floor": 1,
    }

    player = Player(name="Player One")

    spawn_row, spawn_col = _find_spawn_cell(
        world_state["structure"],
        world_state["structure"].get_spawn_position(),
    )
    world_state["structure"]._structure[spawn_row][spawn_col] = PLAYER_CHAR
    player_pos = [spawn_row, spawn_col]

    running = [True]
    inventory_open = [False]
    needs_redraw = [False]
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

            active_map = world_state["structure"]

            if needs_redraw[0]:
                _hide_cursor()
                print_full(active_map)
                current_structure = [row.copy() for row in active_map._structure]
                needs_redraw[0] = False
                continue

            if active_map._structure != current_structure:
                update_changes(active_map, current_structure)
                current_structure = [row.copy() for row in active_map._structure]
            time.sleep(0.05)
    except KeyboardInterrupt:
        running[0] = False
    finally:
        _show_cursor()

    sys.stdout.flush()
    print("Exiting...")
    