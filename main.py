import os
import threading
import time
import sys
from Home import Home, Basement, City
from Player import Player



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
                if y > 1:
                    structure._structure[y][x] = ' '
                    y -= 1
                    player_pos[0] = y
                    structure._structure[y][x] = 'P'
                    
            elif keyboard.lower() == 's':
                structure = world_state["structure"]
                y, x = player_pos[0], player_pos[1]
                if y < structure.height - 2:
                    structure._structure[y][x] = ' '
                    y += 1
                    player_pos[0] = y
                    structure._structure[y][x] = 'P'

            elif keyboard.lower() == 'a':
                structure = world_state["structure"]
                y, x = player_pos[0], player_pos[1]
                if x > 1:
                    structure._structure[y][x] = ' '
                    x -= 1
                    player_pos[1] = x
                    structure._structure[y][x] = 'P'

            elif keyboard.lower() == 'd':
                structure = world_state["structure"]
                y, x = player_pos[0], player_pos[1]
                if x < structure.width - 2:
                    structure._structure[y][x] = ' '
                    x += 1
                    player_pos[1] = x
                    structure._structure[y][x] = 'P'

            elif keyboard.lower() == 'q':
                running_flag[0] = False
                break
            elif keyboard.lower() == 'i' and not inventory_flag[0]:
                _open_inventory_screen(player, inventory_flag, redraw_flag)
            elif keyboard.lower() == 'e':
                structure = world_state["structure"]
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
    current_structure._structure[player_pos[0]][player_pos[1]] = ' '

    destination_name, entry_key = destination_info
    new_structure = areas[destination_name]
    spawn_row, spawn_col = _find_spawn_cell(
        new_structure,
        new_structure.get_entry_spawn(entry_key),
    )
    new_structure._structure[spawn_row][spawn_col] = 'P'

    player_pos[0] = spawn_row
    player_pos[1] = spawn_col
    world_state["structure"] = new_structure
    world_state["name"] = destination_name
    redraw_flag[0] = True


def _find_spawn_cell(structure, preferred):
    row = min(max(1, preferred[0]), structure.height - 2)
    col = min(max(1, preferred[1]), structure.width - 2)
    if structure._structure[row][col] == ' ':
        return row, col

    for i in range(1, structure.height - 1):
        for j in range(1, structure.width - 1):
            if structure._structure[i][j] == ' ':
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
    os.system('cls' if os.name == 'nt' else 'clear')
    player.open_inventory()
    print("\nPress Esc to return to the game...")

    while True:
        if msvcrt.kbhit():
            key = msvcrt.getwch()
            if key == '\u001b':
                break
        time.sleep(0.02)

    os.system('cls' if os.name == 'nt' else 'clear')
    inventory_flag[0] = False
    redraw_flag[0] = True


def print_full(structure):
    # Clear screen, move to top-left, and print full structure with header
    sys.stdout.write('\x1b[2J')
    sys.stdout.write('\x1b[H')
    sys.stdout.write(f"{structure.name}\n")
    for row in structure._structure:
        sys.stdout.write(''.join(row) + '\n')
    sys.stdout.flush()


def update_changes(structure, prev_structure):
    # Only write characters that changed since prev_structure
    row_offset = 1  # account for header line that sits above the grid
    for i, (prev_row, new_row) in enumerate(zip(prev_structure, structure._structure)):
        for j, (pc, nc) in enumerate(zip(prev_row, new_row)):
            if pc != nc:
                _move_cursor(i + 1 + row_offset, j + 1)
                sys.stdout.write(nc)
    sys.stdout.flush()
# Referenz (".\.specstory\history\2025-11-18_16-56Z-key-press-detection-for-player-movement-in-game.md")


if __name__ == "__main__":
    os.system('cls' if os.name == 'nt' else 'clear')
    areas = {
        "home": Home(height=12, width=36),
        "basement": Basement(),
        "city": City(),
    }

    world_state = {
        "name": "home",
        "structure": areas["home"],
    }

    player = Player(name="Player One")

    spawn_row, spawn_col = _find_spawn_cell(
        world_state["structure"],
        world_state["structure"].get_spawn_position(),
    )
    world_state["structure"]._structure[spawn_row][spawn_col] = 'P'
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
    