# Quick Reference: Module Organization (Create by KI)

## Project Structure After Refactoring

```
OTH_Python_Game/
├── spiel.py                    # Main game loop (3,582 → ~2,000 lines after cleanup)
├── Home.py                     # Home/basement/city structures
├── Rooms.py                    # Game rooms/areas
├── Player.py                   # Player class
├── PetSpirit.py                # Pet spirit class and card system
├── NPC.py                      # NPC class
├── Items.py                    # Item system
├── Quests.py                   # Quest system
├── translations.py             # Translation dictionary
│
├── ┌─ HELPER MODULES ─────────────────────────────┐
├── │                                               │
├── ├── battle_system.py         (285 lines, 9 functions)
├── ├── ui_helpers.py            (220 lines, 11 functions)
├── ├── inventory_system.py      (175 lines, 4 functions)
├── ├── map_system.py            (155 lines, 8 functions)
├── ├── npc_system.py            (120 lines, 4 functions)
├── └── save_load_system.py      (310 lines, 6 functions)
│
└── Documentation/
    ├── REFACTORING_SUMMARY.md   # What was refactored and why
    ├── REFACTORING_GUIDE.md     # How to complete the refactoring
    └── README.md                # Game documentation
```

---

## Function Mapping

### battle_system.py
```
create_water_pet()
├─ PetSpirit initialization for harbor pet

Combat Management
├─ ensure_cooldowns(pet)
├─ get_cooldown(pet, card)
├─ set_cooldown(pet, card, turns)
└─ tick_cooldowns(pet)

Shield Management  
├─ ensure_shield_regen(pet)
├─ reset_shield_regen(pet)
└─ tick_shield_regen(pet)

AI & Strategy
├─ evaluate_card_choice(player_pet, enemy_pet, card)
└─ choose_enemy_card(player_pet, enemy_pet)

Core Combat Logic
└─ apply_card_effect(attacker, defender, card, allies)
   ├─ Handles: poison, earth_defense, fortify
   ├─ Handles: team_heal, defense_shield, cleanse
   ├─ Handles: shield_regrow, poison_no_cd
   ├─ Attack/Special/Defense/Heal actions
   └─ Scales damage with pet stats
```

### ui_helpers.py
```
Screen Control
├─ clear_console()
├─ move_cursor(row, col)
├─ hide_cursor()
└─ show_cursor()

Pet Display
├─ format_pet_status(pet)         → Single line: "Name HP X/Y | SH..."
├─ format_pet_details(pet)        → Multi-line with cards
└─ render_cards(pet)              → Formatted card grid with stats

Character Rendering
├─ render_char(char, active_area)
├─ print_full(structure)          → Full screen render
├─ update_changes(...)            → Diff-based update
└─ redraw_npcs(structure, npcs)   → Selective NPC redraw

Animation
└─ animate_action(text, delay)    → Progress bar animation
```

### inventory_system.py
```
Item Management
├─ add_item_to_inventory(player, item)  → 20-item cap, returns bool
└─ offer_item_swap(player, new_item)    → UI when full

Display
├─ get_item_display_name(item)

Navigation
└─ inventory_move(area, cursor_idx, direction, sizes)
   └─ Cursor movement between chest/items/pets grids
```

### map_system.py
```
Pathfinding & Navigation
├─ nearest_walkable(structure, cy, cx)   → BFS
├─ find_path_step(structure, start, target, avoid)  → BFS
└─ find_spawn_cell(structure, preferred) → Safe spawn

NPC Waypoints
├─ compute_city_waypoints(structure)
├─ compute_home_waypoints(structure)

NPC Management
├─ place_npcs_on_map(world_state)
└─ move_npcs(world_state, player_pos)

Area Transitions
├─ resolve_transition(structure, player_pos)  → Check adjacent portals
```

### npc_system.py
```
Dialogue Management
└─ get_dialogue_line(world_state, kind, name, part, status)

Quest Management
├─ update_npc_quest(npc, world_state, player)
   └─ Returns: 'start' | 'in_progress' | 'complete'

NPC Interaction
├─ open_quest_dialogue(npc, world_state, player)  → Major NPC
└─ open_npc_dialogue(npc, world_state, player)    → General NPC
```

### save_load_system.py
```
Game Persistence
├─ load_game(path, areas)  → (player, world_state) or (None, None)
└─ save_game(path, player, world_state)

Main Menu
└─ prompt_start_menu(save_exists)
   └─ Returns: 'new_game' | 'load_game' | 'exit'

In-Game Menus
├─ prompt_exit_menu(player, world_state)
│  └─ Returns: 'continue' | 'save_exit' | 'exit'
└─ prompt_language_menu()
   └─ Returns: 'en' | 'de'
```

---

## Call Dependencies

```
spiel.py (Main Loop)
  │
  ├─→ battle_system.py
  │     ├─→ PetSpirit (from PetSpirit.py)
  │     └─→ translations (get_text)
  │
  ├─→ ui_helpers.py
  │     └─→ translations (get_text)
  │
  ├─→ inventory_system.py
  │     ├─→ Items (Item class)
  │     ├─→ ui_helpers (clear_console)
  │     └─→ translations (get_text)
  │
  ├─→ map_system.py
  │     └─→ collections (deque)
  │
  ├─→ npc_system.py
  │     ├─→ Translations (dictionary)
  │     ├─→ ui_helpers (clear_console)
  │     ├─→ inventory_system (add_item_to_inventory)
  │     └─→ translations (get_text)
  │
  └─→ save_load_system.py
        ├─→ Items (Item, AllStatItem)
        ├─→ PetSpirit (PetSpirit, Card)
        ├─→ Player (Player class)
        ├─→ Quests (QuestSystem)
        ├─→ Rooms (Dungeon, etc.)
        ├─→ ui_helpers (clear_console)
        ├─→ map_system (find_spawn_cell)
        └─→ translations (get_text)
```

---

## Code Metrics

| Metric | Value |
|--------|-------|
| Total Project Lines | ~10,000 |
| spiel.py Original | 3,582 |
| Helper Modules | 1,265 |
| Reduction in spiel.py | ~65% |
| Number of Modules | 6 |
| Total Functions | 42+ |
| Reusability | High |
| Testability | High |

---

## Usage in spiel.py

After importing, use functions directly (without underscore):

```python
# Example: In main game loop
from ui_helpers import clear_console, print_full, update_changes
from battle_system import apply_card_effect, choose_enemy_card
from inventory_system import add_item_to_inventory
from map_system import place_npcs_on_map, move_npcs

# Later in code:
clear_console()
print_full(structure)

# Battle
effect_msg = apply_card_effect(attacker, defender, card)
enemy_choice = choose_enemy_card(player_pet, enemy_pet)

# Inventory
item_added = add_item_to_inventory(player, item)

# Map
place_npcs_on_map(world_state)
move_npcs(world_state, player_pos)
```

---

