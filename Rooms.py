# Copyright (c) 2025 Marlon Fehr
"""
Interior room structures for city buildings.
Each room is a small Structure that players can enter from the city.
"""

import random

from Home import Structure, UTF8, _empty_room, PLAYER_CHAR
from PetSpirit import Card, PetSpirit


class FireStationRoom(Structure):
    """Interior of the Fire Station. Currently a placeholder for future features."""
    
    def __init__(self, height=14, width=30):
        entry_point = (height // 2, width // 2)
        super().__init__("Fire Station Interior", height, width, entry_point=entry_point)
        self._register_connections()
    
    def _build_structure(self, height, width):
        structure = _empty_room(height, width)
        # Draw a simple label
        label = "Fire Station"
        label_row = 2
        label_col = max(2, (width - len(label)) // 2)
        for idx, ch in enumerate(label):
            if label_col + idx < width - 1:
                structure[label_row][label_col + idx] = ch
        
        # Create two exit doors at bottom (matching the city's two entrance doors)
        exit_left = width // 2 - 5
        exit_right = width // 2 + 5
        structure[height - 1][exit_left] = " "
        structure[height - 1][exit_right] = " "
        
        # Draw some fire station equipment indicators
        # Fire truck bay indicator
        bay_row = height - 4
        for col in range(width // 4, 3 * width // 4):
            if bay_row > 3:
                structure[bay_row][col] = "="
        
        return structure
    
    def _register_connections(self):
        # Two portals to return to the city's fire station location (matching two doors)
        exit_left = self.width // 2 - 5
        exit_right = self.width // 2 + 5
        
        self.allow_walkable(" ")
        
        # Left door portal
        self.register_portal(
            (self.height - 1, exit_left),
            "city",
            "city_fire_station"
        )
        # Right door portal
        self.register_portal(
            (self.height - 1, exit_right),
            "city",
            "city_fire_station"
        )
        
        # Entry point (spawn between the two doors when entering)
        self.register_entry_point(
            "fire_station_entry",
            (self.height - 2, self.width // 2)
        )


class HospitalRoom(Structure):
    """Interior of the Hospital. Players come here to heal their pets for free."""
    
    def __init__(self, height=10, width=20):
        entry_point = (height // 2, width // 2)
        self._healing_cross_pos = (height // 2, width // 2)  # Store cross position
        super().__init__("Hospital Interior", height, width, entry_point=entry_point)
        self._register_connections()
    
    def _build_structure(self, height, width):
        structure = _empty_room(height, width)
        # Draw a simple label
        label = "Hospital"
        label_row = 2
        label_col = max(2, (width - len(label)) // 2)
        for idx, ch in enumerate(label):
            if label_col + idx < width - 1:
                structure[label_row][label_col + idx] = ch
        
        # Draw a simple cross to indicate medical facility
        center_row = height // 2
        center_col = width // 2
        if 1 < center_row < height - 1 and 1 < center_col < width - 1:
            structure[center_row][center_col] = "+"
            if center_row - 1 > 1:
                structure[center_row - 1][center_col] = "|"
            if center_row + 1 < height - 1:
                structure[center_row + 1][center_col] = "|"
            if center_col - 1 > 1:
                structure[center_row][center_col - 1] = "-"
            if center_col + 1 < width - 1:
                structure[center_row][center_col + 1] = "-"
        
        # Create exit door at bottom center (make it walkable)
        exit_col = width // 2
        structure[height - 1][exit_col] = " "
        
        return structure
    
    def _register_connections(self):
        exit_col = self.width // 2
        self.allow_walkable(" ")
        self.register_portal(
            (self.height - 1, exit_col),
            "city",
            "city_hospital"
        )
        self.register_entry_point(
            "hospital_entry",
            (self.height - 2, exit_col)
        )
    
    def heal_all_pets(self, player):
        """Heal all pets in the player's pet inventory to max health."""
        for pet in player._pet_inventory:
            if pet != "Empty" and hasattr(pet, 'max_health'):
                pet.health = pet.max_health


class LibraryRoom(Structure):
    """Interior of the Library. Players come here to feed items to pets to boost stats."""
    
    def __init__(self, height=10, width=20):
        entry_point = (height // 2, width // 2)
        super().__init__("Library Interior", height, width, entry_point=entry_point)
        self._register_connections()
    
    def _build_structure(self, height, width):
        structure = _empty_room(height, width)
        # Draw a simple label
        label = "Library"
        label_row = 2
        label_col = max(2, (width - len(label)) // 2)
        for idx, ch in enumerate(label):
            if label_col + idx < width - 1:
                structure[label_row][label_col + idx] = ch
        
        # Draw some simple bookshelf indicators
        for row in range(4, height - 2, 2):
            for col in range(2, width - 2):
                if col % 3 == 0:
                    structure[row][col] = "#"
        
        # Create exit door at bottom center (make it walkable)
        exit_col = width // 2
        structure[height - 1][exit_col] = " "
        
        return structure
    
    def _register_connections(self):
        exit_col = self.width // 2
        self.allow_walkable(" ")
        self.register_portal(
            (self.height - 1, exit_col),
            "city",
            "city_library"
        )
        self.register_entry_point(
            "library_entry",
            (self.height - 2, exit_col)
        )


class MarketRoom(Structure):
    """Interior of the Market. Players come here to trade items (feature for later)."""
    
    def __init__(self, height=10, width=20):
        entry_point = (height // 2, width // 2)
        super().__init__("Market Interior", height, width, entry_point=entry_point)
        self._register_connections()
    
    def _build_structure(self, height, width):
        structure = _empty_room(height, width)
        # Draw a simple label
        label = "Market"
        label_row = 2
        label_col = max(2, (width - len(label)) // 2)
        for idx, ch in enumerate(label):
            if label_col + idx < width - 1:
                structure[label_row][label_col + idx] = ch
        
        # Draw some simple stall indicators
        for col in range(4, width - 2, 4):
            structure[height // 2][col] = "="
            if height // 2 + 1 < height - 1:
                structure[height // 2 + 1][col] = "|"
        
        # Create exit door at bottom center (make it walkable)
        exit_col = width // 2
        structure[height - 1][exit_col] = " "
        
        return structure
    
    def _register_connections(self):
        exit_col = self.width // 2
        self.allow_walkable(" ")
        self.register_portal(
            (self.height - 1, exit_col),
            "city",
            "city_market"
        )
        self.register_entry_point(
            "market_entry",
            (self.height - 2, exit_col)
        )


class CityHallRoom(Structure):
    """Interior of City Hall. Players meet NPCs and get quests (feature for later)."""
    
    def __init__(self, height=10, width=20):
        entry_point = (height // 2, width // 2)
        super().__init__("City Hall Interior", height, width, entry_point=entry_point)
        self._register_connections()
    
    def _build_structure(self, height, width):
        structure = _empty_room(height, width)
        # Draw a simple label
        label = "City Hall"
        label_row = 2
        label_col = max(2, (width - len(label)) // 2)
        for idx, ch in enumerate(label):
            if label_col + idx < width - 1:
                structure[label_row][label_col + idx] = ch
        
        # Draw a simple desk indicator
        center_row = height // 2
        center_col = width // 2
        if 1 < center_row < height - 1:
            for col in range(max(2, center_col - 3), min(width - 1, center_col + 4)):
                structure[center_row][col] = "="
        
        # Create exit door at bottom center (make it walkable)
        exit_col = width // 2
        structure[height - 1][exit_col] = " "
        
        return structure
    
    def _register_connections(self):
        exit_col = self.width // 2
        self.allow_walkable(" ")
        self.register_portal(
            (self.height - 1, exit_col),
            "city",
            "city_cityhall"
        )
        self.register_entry_point(
            "cityhall_entry",
            (self.height - 2, exit_col)
        )


class Dungeon(Structure):
    """Simple dungeon floor: two exits (left -> city, right -> next floor).
    Floors are regenerated via `generate_floor(floor_number)` which updates
    layout and enemy count. The right exit should only be usable after
    `enemies_remaining` is 0 (combat system will decrement it).
    """

    def __init__(self, floor=1, height=18, width=48):
        self.floor = floor
        self.enemies = {}
        self.last_enemy_move_time = 0
        super().__init__(f"Dungeon L{floor}", height, width, entry_point=(height // 2, 2))
        # initialize portals and generation
        self._setup_base()
        self._spawn_enemies(self.floor)

    def _build_structure(self, height, width):
        structure = _empty_room(height, width)
        mid_row = height // 2
        # carve a simple corridor
        for c in range(1, width - 1):
            structure[mid_row][c] = " "

        # mark tentative encounter tiles with '*'
        # (these will be interpreted by game logic)
        for c in range(4, width - 4, 6):
            structure[mid_row - 1][c] = "*"

        # make left and right border cells walkable (exits)
        structure[mid_row][0] = " "
        structure[mid_row][width - 1] = " "
        return structure

    def _setup_base(self):
        # portals: left exit -> city, right exit -> dungeon (next floor)
        mid_row = self.height // 2
        left_coord = (mid_row, 0)
        right_coord = (mid_row, self.width - 1)
        # clear any existing portals and entry points for regeneration
        self.portals = {}
        self.entry_points = {}
        # allow encounter tiles and enemy positions to be walked on
        self.allow_walkable({"*", "E"})
        self.register_portal(left_coord, "city", "city_dungeon_west")
        # right portal leads to the next floor (same area name)
        self.register_portal(right_coord, "dungeon", "next_floor")
        # entry positions when entering from city or from previous floor
        self.register_entry_point("dungeon_entry", (mid_row, 1))
        self.register_entry_point("stairs_up", (mid_row, self.width - 2))

        # default enemies (will be adjusted by generate_floor)
        self.enemies_remaining = 0

    def generate_floor(self, floor_number):
        # regenerate the terrain and reset portals/encounters
        self.floor = floor_number
        self.name = f"Dungeon L{floor_number}"  
        layout = self._build_structure(self.height, self.width)
        self._terrain = [row.copy() for row in layout]
        self._structure = [row.copy() for row in layout]
        # reset portals and entry points
        self._setup_base()
        # place a simple count of enemies based on floor number
        self._spawn_enemies(floor_number)

    def defeat_enemy(self):
        if self.enemies_remaining > 0:
            self.enemies_remaining -= 1

    def can_advance(self):
        return self.enemies_remaining <= 0

    def _spawn_enemies(self, floor_number):
        """Populate encounter tiles with enemy PetSpirits for the floor."""
        encounter_cells = self._gather_encounter_tiles()
        random.shuffle(encounter_cells)
        desired = min(len(encounter_cells), max(1, floor_number))
        self.enemies = {}
        # Place enemies on the map as 'E' characters
        for coord in encounter_cells[:desired]:
            self.enemies[coord] = self._create_enemy_for_floor(floor_number)
            r, c = coord
            # Clear encounter marker and place enemy
            self._structure[r][c] = 'E'
            self._terrain[r][c] = ' '
        self.enemies_remaining = len(self.enemies)

    def _gather_encounter_tiles(self):
        tiles = []
        for r, row in enumerate(self._structure):
            for c, ch in enumerate(row):
                if ch == "*":
                    tiles.append((r, c))
        return tiles

    def _create_enemy_for_floor(self, floor_number):
        """Create a lightweight PetSpirit enemy tuned to the floor."""
        element = random.choice(PetSpirit.ELEMENTS)
        name_pool = [
            "Wisp",
            "Cinder",
            "Mossling",
            "Tide",
            "Pebble",
            "Gust",
        ]
        name = random.choice(name_pool) + f" L{floor_number}"
        base_health = 40 + floor_number * 10
        base_attack = 8 + floor_number * 2
        base_defense = 4 + floor_number
        shield_cap = 8 + floor_number
        enemy = PetSpirit(
            name,
            element,
            level=floor_number,
            health=base_health,
            ad=base_attack,
            shield=shield_cap,
            defense_power=base_defense,
        )
        enemy.shield = shield_cap
        # basic deck so all enemies can act
        enemy.add_card("attack", Card("Bite", "attack", 0, "Simple strike"))
        enemy.add_card("defense", Card("Guard", "defense", base_defense, "Raise shield"))
        enemy.add_card("heal", Card("Rest", "heal", 8 + floor_number * 2, "Recover some vigor"))
        enemy.add_card("special", Card("Surge", "special", 20 + floor_number * 4, "Unleash elemental power"))
        return enemy

    def get_enemy_at(self, coord):
        return self.enemies.get(coord)

    def mark_enemy_defeated(self, coord):
        if coord in self.enemies:
            del self.enemies[coord]
            self.enemies_remaining = max(0, self.enemies_remaining - 1)
            row, col = coord
            if self._structure[row][col] == "E":
                self._structure[row][col] = " "
            self._terrain[row][col] = " "

    def move_enemies_toward_player(self, player_pos):
        """Move each enemy one step closer to the player. Returns list of enemy coords that reached player."""
        import time
        
        # Only move enemies every 0.5 seconds
        current_time = time.time()
        if current_time - self.last_enemy_move_time < 0.5:
            return []
        self.last_enemy_move_time = current_time
        
        collisions = []
        new_positions = {}
        
        for enemy_pos, enemy in list(self.enemies.items()):
            er, ec = enemy_pos
            pr, pc = player_pos
            
            # Calculate direction to player (simple pathfinding)
            dr = 0 if pr == er else (1 if pr > er else -1)
            dc = 0 if pc == ec else (1 if pc > ec else -1)
            
            # Try to move toward player
            new_r, new_c = er + dr, ec + dc
            
            # Check if new position is walkable and not occupied by another enemy
            if (new_r, new_c) == (pr, pc):
                # Enemy reached player - collision!
                collisions.append(enemy_pos)
                new_positions[enemy_pos] = enemy
            elif self.is_walkable(new_r, new_c) and self._structure[new_r][new_c] not in ['E', PLAYER_CHAR]:
                # Move enemy to new position
                self._structure[er][ec] = ' '
                self._structure[new_r][new_c] = 'E'
                new_positions[(new_r, new_c)] = enemy
            else:
                # Can't move, stay in place
                new_positions[enemy_pos] = enemy
        
        self.enemies = new_positions
        return collisions
