# Save/Load System Module
# Contains game serialization and deserialization functions

import os
import json
import time
import msvcrt
from Items import Item
from PetSpirit import PetSpirit, Card
from Player import Player
from ui_helpers import clear_console
from translations import get_text


def load_game(path, areas):
    """Load game state from JSON file. Returns (player, world_state) or (None, None)."""
    if not os.path.exists(path):
        return None, None
    try:
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        pinfo = data.get('player', {})
        player = Player(name=pinfo.get('name', 'Player'))
        player.score = pinfo.get('score', 0)
        
        # Load items - deserialize Item objects
        player._item_inventory = []
        for item_data in pinfo.get('items', []):
            if isinstance(item_data, dict) and item_data.get('_type') == 'Item':
                # Check if this is an AllStatItem
                if item_data.get('stat') == 'all':
                    from Items import AllStatItem
                    item = AllStatItem(
                        name=item_data['name'],
                        power=item_data['power'],
                        description=item_data['description'],
                        rarity=item_data.get('rarity', 'Epic')
                    )
                else:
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

        # Apply any AllStatItems (passive fire station items) to all loaded pets
        from Items import AllStatItem
        for item in player._item_inventory:
            if isinstance(item, AllStatItem):
                item.apply_to_all_pets(player)

        winfo = data.get('world', {})
        area_name = winfo.get('area', 'home')
        dungeon_floor = winfo.get('dungeon_floor', 1)
        pos = winfo.get('player_pos', [None, None])

        # Select structure
        from map_system import find_spawn_cell
        from Rooms import Dungeon
        
        structure = areas.get(area_name, areas.get('home'))
        # Handle dungeon regeneration
        if area_name == 'dungeon' and 'dungeon' in areas:
            areas['dungeon'].generate_floor(dungeon_floor)
            structure = areas['dungeon']

        # Determine spawn
        if isinstance(pos, list) and len(pos) == 2 and all(isinstance(x, int) for x in pos):
            spawn_row, spawn_col = pos
            spawn_row, spawn_col = find_spawn_cell(structure, (spawn_row, spawn_col))
        else:
            spawn_row, spawn_col = find_spawn_cell(structure, structure.get_spawn_position())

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
            from battle_system import create_water_pet
            water_pet_exists = any(
                hasattr(p, 'name') and p.name == 'Droplet' 
                for p in player._pet_inventory
            )
            if not water_pet_exists:
                water_pet = create_water_pet()
                player.add_pet(water_pet)

        return player, world_state
    except Exception:
        return None, None


def save_game(path, player: Player, world_state: dict):
    """Serialize minimal game state to a JSON file."""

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


def prompt_start_menu(save_exists: bool):
    """Startup menu offering New Game, Load Game (if present), Exit."""
    options = ['New Game'] + (['Load Game'] if save_exists else []) + ['Exit']
    idx = 0

    def draw():
        clear_console()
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


def prompt_exit_menu(player: Player, world_state: dict):
    """Blocking exit menu: Continue, Save & Exit, Exit."""
    options = ["Continue", "Save & Exit", "Exit"]
    idx = 0

    def draw():
        clear_console()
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


def prompt_language_menu():
    """Prompt the user to select a language for a new world."""
    langs = ['English', 'Deutsch']
    codes = ['en', 'de']
    idx = 0

    def draw():
        clear_console()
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
