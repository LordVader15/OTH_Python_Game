import os
import threading
import time
from Home import Home


def _key_listener(home, player_pos, running_flag):
    import msvcrt
    while running_flag[0]:
        if msvcrt.kbhit():
            keyboard = msvcrt.getwch()
            if not keyboard:
                continue
            
            if keyboard.lower() == 'w':
                r, c = player_pos[0], player_pos[1]
                if r > 1:  
                    home._structure[r][c] = ' '
                    
                    r -= 1
                    player_pos[0] = r
                    home._structure[r][c] = 'P'
            
            elif keyboard.lower() == 'q':
                running_flag[0] = False
                break
        time.sleep(0.02)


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

    home.print_structure()
    current_structure = [row.copy() for row in home._structure]

    try:
        while running[0]:
            if home._structure != current_structure:
                os.system('cls' if os.name == 'nt' else 'clear')
                home.print_structure()
                current_structure = [row.copy() for row in home._structure]
            time.sleep(0.05)
    except KeyboardInterrupt:
        running[0] = False

    print("Exiting...")
    