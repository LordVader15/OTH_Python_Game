import os
import threading
import time
import sys
from Home import Home

# optional Windows ANSI support
try:
    import colorama
except Exception:
    colorama = None


def _key_listener(home, player_pos, running_flag):
    import msvcrt
    while running_flag[0]:
        if msvcrt.kbhit():
            keyboard = msvcrt.getwch()
            if not keyboard:
                continue
            
            if keyboard.lower() == 'w':
                y, x = player_pos[0], player_pos[1]
                if y > 1:  
                    home._structure[y][x] = ' '
                    
                    y -= 1
                    player_pos[0] = y
                    home._structure[y][x] = 'P'
                    
            elif keyboard.lower() == 's':
                y, x = player_pos[0], player_pos[1]
                if y < home.height - 2:  
                    home._structure[y][x] = ' '
                    
                    y += 1
                    player_pos[0] = y
                    home._structure[y][x] = 'P'

            elif keyboard.lower() == 'a':
                y, x = player_pos[0], player_pos[1]
                if x > 1:  
                    home._structure[y][x] = ' '
                    
                    x -= 1
                    player_pos[1] = x
                    home._structure[y][x] = 'P'

            elif keyboard.lower() == 'd':
                y, x = player_pos[0], player_pos[1]
                if x < home.width - 2:  
                    home._structure[y][x] = ' '
                    
                    x += 1
                    player_pos[1] = x
                    home._structure[y][x] = 'P'

            elif keyboard.lower() == 'q':
                running_flag[0] = False
                break
        time.sleep(0.02)
    
    # end of _key_listener


def _move_cursor(row: int, col: int):
    # ANSI escape sequence to move cursor (1-based)
    sys.stdout.write(f"\x1b[{row};{col}H")


def _hide_cursor():
    sys.stdout.write('\x1b[?25l')


def _show_cursor():
    sys.stdout.write('\x1b[?25h')


def print_full(home: Home):
    # Move to top-left and print full structure
    sys.stdout.write('\x1b[H')
    for row in home._structure:
        sys.stdout.write(''.join(row) + '\n')
    sys.stdout.flush()


def update_changes(home: Home, prev_structure):
    # Only write characters that changed since prev_structure
    for i, (prev_row, new_row) in enumerate(zip(prev_structure, home._structure)):
        for j, (pc, nc) in enumerate(zip(prev_row, new_row)):
            if pc != nc:
                _move_cursor(i + 1, j + 1)
                sys.stdout.write(nc)
    sys.stdout.flush()
# Referenz (".\.specstory\history\2025-11-18_16-56Z-key-press-detection-for-player-movement-in-game.md")


if __name__ == "__main__":
    os.system('cls' if os.name == 'nt' else 'clear')
    home = Home(height=10, width=30)

    # place a test player 'P' somewhere inside the house
    start_r = home.height // 2
    start_c = home.width // 2
    if home._structure[start_r][start_c] != ' ':
        # find first empty spot inside borders
        placed = False
        for i in range(1, home.height - 1):
            for j in range(1, home.width - 1):
                if home._structure[i][j] == ' ':
                    start_r, start_c = i, j
                    placed = True
                    break
            if placed:
                break

    home._structure[start_r][start_c] = 'P'
    player_pos = [start_r, start_c]

    running = [True]
    listener = threading.Thread(target=_key_listener, args=(home, player_pos, running), daemon=True)
    listener.start()

    # initialize Windows ANSI support if available
    if colorama:
        try:
            colorama.init()
        except Exception:
            pass

    # hide cursor and print initial full map
    _hide_cursor()
    print_full(home)
    current_structure = [row.copy() for row in home._structure]

    try:
        while running[0]:
            if home._structure != current_structure:
                update_changes(home, current_structure)
                current_structure = [row.copy() for row in home._structure]
            time.sleep(0.05)
    except KeyboardInterrupt:
        running[0] = False
    finally:
        # ensure cursor is restored when exiting
        _show_cursor()

    sys.stdout.flush()
    print("Exiting...")
    