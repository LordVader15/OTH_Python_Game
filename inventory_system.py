# Inventory System Module
# Contains inventory management, item swapping, and related functions

import time
import msvcrt
from Items import Item
from ui_helpers import clear_console, format_pet_details
from translations import get_text


def add_item_to_inventory(player, item):
    """Add an item to the first available empty slot in the player's inventory.
    Returns True if added, False if rejected.
    Maximum 20 items allowed. If full, prompts user to swap.
    """
    # Count actual items (not "Empty" slots)
    actual_items = [slot for slot in player._item_inventory if isinstance(slot, Item)]
    
    # Find first empty slot and place item there
    for i, slot in enumerate(player._item_inventory):
        if slot == "Empty" or not isinstance(slot, Item):
            player._item_inventory[i] = item
            return True
    
    # If we have fewer than 20 items, append
    if len(actual_items) < 20:
        player._item_inventory.append(item)
        return True
    
    # Inventory is full (20 items) - offer swap
    return offer_item_swap(player, item)


def offer_item_swap(player, new_item):
    """
    Prompt player to swap a current item for a new one when inventory is full (20 items).
    Returns True if item was added, False if player skipped.
    """
    # Get only actual items
    items = [slot for slot in player._item_inventory if isinstance(slot, Item)]
    if len(items) < 20:
        # Not actually full, shouldn't happen
        player._item_inventory.append(new_item)
        return True
    
    cursor = 0
    
    def draw_swap_menu():
        clear_console()
        print("=" * 70)
        print(get_text('ui', 'inventory_full_header').center(70))
        print("=" * 70)
        print()
        print(get_text('ui', 'inventory_new_item'))
        print(f"  >>> {new_item}")
        print(f"      {new_item.description}")
        print()
        print("=" * 70)
        print(get_text('ui', 'inventory_select_replace'))
        print("=" * 70)
        print()
        
        for idx, item in enumerate(items):
            marker = "▶" if idx == cursor else " "
            print(f"{marker} {idx + 1}. {item}")
            if idx == cursor:
                print(f"     {item.description}")
        
        print()
        print("=" * 70)
        print(get_text('ui', 'inventory_swap_controls'))
        print("=" * 70)
    
    draw_swap_menu()
    
    while True:
        if msvcrt.kbhit():
            ch = msvcrt.getwch()
            if ch == '\x1b':  # ESC
                return False  # User skipped the swap
            elif ch in ('\x00', '\xe0'):  # Arrow keys
                code = msvcrt.getwch()
                if code == 'H':  # Up
                    cursor = max(0, cursor - 1)
                    draw_swap_menu()
                elif code == 'P':  # Down
                    cursor = min(len(items) - 1, cursor + 1)
                    draw_swap_menu()
            elif ch.lower() == 'w':
                cursor = max(0, cursor - 1)
                draw_swap_menu()
            elif ch.lower() == 's':
                cursor = min(len(items) - 1, cursor + 1)
                draw_swap_menu()
            elif ch == '\r':  # Enter - swap
                # Find the slot index in the full inventory for this item
                item_to_replace = items[cursor]
                for i, slot in enumerate(player._item_inventory):
                    if slot is item_to_replace:
                        player._item_inventory[i] = new_item
                        clear_console()
                        print("=" * 60)
                        print(get_text('ui', 'inventory_swapped').format(item_to_replace.name, new_item.name))
                        print("=" * 60)
                        time.sleep(1.0)
                        return True
                # Shouldn't reach here
                return False
        time.sleep(0.02)


def get_item_display_name(item):
    """Get a short display name for an item."""
    if isinstance(item, Item):
        # Show item name with type symbol (ASCII to keep widths stable)
        type_symbol = "PERM" if item.item_type == "permanent" else "TEMP"
        name = getattr(item, "name", None) or ""
        return f"{name} {type_symbol}".strip() if name else str(item)
    else:
        return str(item) if item is not None else ""


def inventory_move(area: str, cursor_idx: int, direction: str, sizes: dict):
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
