# Copyright (c) 2025 Marlon Fehr
UTF8 = {
    "horizontal_line": "\u2501",
    "vertical_line": "\u2503",
    "top_left_corner": "\u250F",
    "top_right_corner": "\u2513",
    "bottom_left_corner": "\u2517",
    "bottom_right_corner": "\u251B",
    "top_vertical": "\u2579",
    "bottom_vertical": "\u257B",
    "left_horizontal": "\u2578",
    "right_horizontal": "\u257A",
}

PLAYER_CHAR = '◉'


def _empty_room(height, width):
    structure = []
    for i in range(height):
        row = []
        for j in range(width):
            if i == 0 or i == height - 1:
                row.append(UTF8["horizontal_line"])
            elif j == 0 or j == width - 1:
                row.append(UTF8["vertical_line"])
            else:
                row.append(" ")
        structure.append(row)
    structure[0][0] = UTF8["top_left_corner"]
    structure[0][width - 1] = UTF8["top_right_corner"]
    structure[height - 1][0] = UTF8["bottom_left_corner"]
    structure[height - 1][width - 1] = UTF8["bottom_right_corner"]
    return structure


class Structure:
    def __init__(self, name, height, width, entry_point=None):
        self.name = name
        self.height = height
        self.width = width
        self.entry_point = entry_point or (height // 2, width // 2)
        self.portals = {}
        self.entry_points = {}
        self.walkable_tiles = {" "}
        layout = self._build_structure(height, width)
        self._terrain = [row.copy() for row in layout]
        self._structure = [row.copy() for row in layout]

    def _build_structure(self, height, width):
        raise NotImplementedError

    def register_portal(self, coord, destination, entry_key):
        self.portals[coord] = {"destination": destination, "entry_key": entry_key}

    def register_entry_point(self, entry_key, coord):
        self.entry_points[entry_key] = coord

    def get_portal_destination(self, coord):
        data = self.portals.get(coord)
        if not data:
            return None
        return data["destination"], data["entry_key"]

    def get_entry_spawn(self, entry_key):
        return self.entry_points.get(entry_key, self.entry_point)

    def get_spawn_position(self):
        return self.entry_point

    def print_structure(self):
        print(f"{self.name}:")
        for row in self._structure:
            print("".join(row))

    def allow_walkable(self, chars):
        self.walkable_tiles.update(chars)

    def is_walkable(self, row, col):
        if not (0 <= row < self.height and 0 <= col < self.width):
            return False
        return self._structure[row][col] in self.walkable_tiles

    def char_is_walkable(self, char):
        return char in self.walkable_tiles

    def restore_cell(self, row, col):
        if 0 <= row < self.height and 0 <= col < self.width:
            self._structure[row][col] = self._terrain[row][col]


class Home(Structure):
    def __init__(self, height=12, width=36):
        self._city_gate_top = max(1, height // 2 - 1)
        self._city_gate_bottom = min(height - 2, self._city_gate_top + 1)
        self._basement_left = max(1, width // 2 - 1)
        self._basement_right = min(width - 2, self._basement_left + 1)
        entry_point = (height // 2, width // 2)
        super().__init__("Home", height, width, entry_point=entry_point)
        self._register_connections()

    def _build_structure(self, height, width):
        structure = _empty_room(height, width)

        structure[self._city_gate_top][width - 1] = UTF8["top_vertical"]
        structure[self._city_gate_bottom][width - 1] = UTF8["bottom_vertical"]

        structure[height - 1][self._basement_left] = UTF8["left_horizontal"]
        structure[height - 1][self._basement_right] = UTF8["right_horizontal"]

        return structure

    def _register_connections(self):
        self.register_portal(
            (self._city_gate_top, self.width - 1),
            "city",
            "city_west_top",
        )
        self.register_portal(
            (self._city_gate_bottom, self.width - 1),
            "city",
            "city_west_bottom",
        )
        self.register_portal(
            (self.height - 1, self._basement_left),
            "basement",
            "basement_north_left",
        )
        self.register_portal(
            (self.height - 1, self._basement_right),
            "basement",
            "basement_north_right",
        )

        self.register_entry_point(
            "home_east_top",
            (self._city_gate_top, self.width - 2),
        )
        self.register_entry_point(
            "home_east_bottom",
            (self._city_gate_bottom, self.width - 2),
        )
        self.register_entry_point(
            "home_south_left",
            (self.height - 2, self._basement_left),
        )
        self.register_entry_point(
            "home_south_right",
            (self.height - 2, self._basement_right),
        )


class Basement(Structure):
    def __init__(self, height=20, width=32):
        self._stair_left = max(1, width // 2 - 1)
        self._stair_right = min(width - 2, self._stair_left + 1)
        entry_point = (height - 3, width // 2)
        super().__init__("Basement", height, width, entry_point=entry_point)
        self._register_connections()

    def _build_structure(self, height, width):
        structure = _empty_room(height, width)

        structure[0][self._stair_left] = UTF8["left_horizontal"]
        structure[0][self._stair_right] = UTF8["right_horizontal"]

        
        art_box = [
            "  ______",
            " /\\__;;_\\",
            "| /     /",
            "`.     .",
            "|\\      \\",
            "| |-----|",
            " \\|_____|",
            "ejm97",
        ]
        # art from: https://www.asciiart.eu/miscellaneous/other
        art_row = 2
        for r, line in enumerate(art_box):
            if art_row + r >= height - 1:
                break
            for c, ch in enumerate(line[: max(0, width - 4)]):
                structure[art_row + r][2 + c] = ch

        # record chest/art bounding box for interaction checks
        art_width = max((len(l) for l in art_box), default=0)
        art_height = len(art_box)
        # left column where art is written is offset 2
        self._chest_bbox = (
            art_row,  # top
            2,        # left
            art_row + art_height - 1,  # bottom
            2 + art_width - 1,         # right
        )
        # persistent chest contents (5x5 grid)
        total = 5 * 5
        if not hasattr(self, "_chest_contents"):
            from PetSpirit import PetSpirit, Card
            # Create the first fire spirit pet for the player
            fire_spirit = PetSpirit("Ember", "Fire", level=1, health=100, ad=10, defense_power=5)
            # Add basic cards to the fire spirit
            # Removed awkward extra description text from Flame Strike
            fire_spirit.add_card("attack", Card("Flame Strike", "attack", 0, ""))
            fire_spirit.add_card("defense", Card("Flame Shield", "defense", 15, "Protect with fire aura"))
            fire_spirit.add_card("heal", Card("Warm Embrace", "heal", 20, "Heal with warmth"))
            fire_spirit.add_card("special", Card("Inferno", "special", 40, "Unleash all flames"))
            
            self._chest_contents = [fire_spirit] + ["Empty"] * (total - 1)

        return structure

    def _register_connections(self):
        self.register_portal(
            (0, self._stair_left),
            "home",
            "home_south_left",
        )
        self.register_portal(
            (0, self._stair_right),
            "home",
            "home_south_right",
        )

        self.register_entry_point(
            "basement_north_left",
            (1, self._stair_left),
        )
        self.register_entry_point(
            "basement_north_right",
            (1, self._stair_right),
        )


class City(Structure):
    def __init__(self, height=26, width=84):
        self._gate_row_top = max(1, height // 2 - 1)
        self._gate_row_bottom = min(height - 2, self._gate_row_top + 1)
        entry_point = (height // 2, 3)
        super().__init__("City", height, width, entry_point=entry_point)
        self._register_connections()

    def _build_structure(self, height, width):
        structure = _empty_room(height, width)

        # Home entrance on the left (west)
        structure[self._gate_row_top][0] = UTF8["top_vertical"]
        structure[self._gate_row_bottom][0] = UTF8["bottom_vertical"]
        self._reinforce_border(structure)
        structure[self._gate_row_top][0] = UTF8["top_vertical"]
        structure[self._gate_row_bottom][0] = UTF8["bottom_vertical"]
        
        # Dungeon entrance on the right (east) - similar to home entrance
        dungeon_row = height // 2
        structure[dungeon_row][width - 1] = UTF8["top_vertical"]

        road_row = height - 4
        walkway_upper = 6
        walkway_mid = min(11, road_row - 7)
        walkway_lower = min(16, road_row - 4)

        self.allow_walkable({"▦", "·", "═", "╫"})
        self._draw_boulevard(structure, road_row)

        for row in (walkway_upper, walkway_mid, walkway_lower):
            self._lay_walkway(structure, row)

        skyline = "City Center District"
        start_col = max(2, (width - len(skyline)) // 2)
        self._write_text(structure, 1, start_col, skyline, len(skyline))

        self._connect_vertical_path(structure, 1, road_row, 3, road_row=road_row)
        self._connect_vertical_path(structure, 1, road_row, width - 4, road_row=road_row)

        main_cols = (width // 2, width // 2 - 18, width // 2 + 18)
        for col in main_cols:
            overwrite = col == width // 2
            self._connect_vertical_path(structure, walkway_upper, walkway_lower, col, overwrite=overwrite)
            self._connect_vertical_path(
                structure,
                walkway_lower,
                road_row,
                col,
                road_row=road_row,
                overwrite=overwrite,
            )

        fire_top, fire_left = 2, 4
        fire_width = 18
        self._draw_building(
            structure,
            top=fire_top,
            left=fire_left,
            height=6,
            width=fire_width,
            label="FIRE STATION",
            door_cols=[fire_left + 6, fire_left + 11],
            window_rows=[2, 3],
            window_char="▥",
            wall_char="█",
            fill_char="▒",
            roof=True,
        )

        hospital_top = 2
        hospital_left = width - fire_left - fire_width
        self._draw_building(
            structure,
            top=hospital_top,
            left=hospital_left,
            height=6,
            width=fire_width,
            label="HOSPITAL",
            door_cols=[hospital_left + fire_width // 2],
            window_rows=[2, 3],
            window_char="□",
            wall_char="█",
            fill_char="░",
            roof=True,
        )
        self._draw_hospital_cross(
            structure,
            center_row=hospital_top + 3,
            center_col=hospital_left + fire_width // 2,
        )

        hall_top = 2
        hall_left = width // 2 - 12
        self._draw_building(
            structure,
            top=hall_top,
            left=hall_left,
            height=6,
            width=24,
            label="CITY HALL",
            door_cols=[hall_left + 11, hall_left + 12],
            window_rows=[2, 3],
            window_char="▣",
            wall_char="▓",
            fill_char="░",
            roof=True,
        )

        library_top = walkway_mid + 1
        library_left = 5
        self._draw_building(
            structure,
            top=library_top,
            left=library_left,
            height=4,
            width=16,
            label="LIBRARY",
            door_cols=[library_left + 7],
            window_rows=[2],
            window_char="⌑",
            wall_char="█",
            fill_char="░",
            roof=True,
        )

        market_top = walkway_mid + 2
        market_left = width - 28
        self._draw_building(
            structure,
            top=market_top,
            left=market_left,
            height=5,
            width=22,
            label="MARKET",
            door_cols=[market_left + 10],
            window_rows=[2],
            window_char="▧",
            wall_char="█",
            fill_char="▒",
            awning=False,
        )

        plaza_top = walkway_mid + 1
        plaza_height = max(3, walkway_lower - plaza_top - 1)
        plaza_left = width // 2 - 8
        self._draw_plaza(
            structure,
            top=plaza_top,
            left=plaza_left,
            height=plaza_height,
            width=16,
        )

        park_top = walkway_lower + 1
        park_left = width // 2 - 14
        park_height = max(2, road_row - park_top - 1)
        self._decorate_park(
            structure,
            top=park_top,
            left=park_left,
            height=park_height,
            width=28,
        )
        self._connect_vertical_path(
            structure,
            walkway_lower,
            park_top + park_height // 2,
            width // 2,
            overwrite=True,
        )

        # Harbor in the lower part of the city
        harbor_top = height - 4
        harbor_left = 6
        harbor_right = width - 6
        pier_row = harbor_top - 1
        self.allow_walkable({"⌖"})
        for r in range(harbor_top, height - 1):
            for c in range(harbor_left, harbor_right):
                structure[r][c] = "~" if (r + c) % 2 == 0 else "`"
        for c in range(harbor_left, harbor_right):
            if structure[pier_row][c] == " ":
                structure[pier_row][c] = "▦"
        spot_col = (harbor_left + harbor_right) // 2
        structure[pier_row][spot_col] = "⌖"
        self.harbor_spot = (pier_row, spot_col)
        # Center HARBOR text above the pier
        harbor_text = "HARBOR"
        harbor_col = max(2, spot_col - len(harbor_text) // 2)
        self._write_text(structure, pier_row - 2, harbor_col, harbor_text, 10)
        self._connect_vertical_path(
            structure,
            walkway_lower,
            pier_row,
            spot_col,
            overwrite=True,
        )

        lamppost_cols = range(12, width - 12, 10)
        for col in lamppost_cols:
            self._place_lamp(structure, walkway_upper + 1, col)
            self._place_lamp(structure, walkway_mid - 1, col)
            self._place_lamp(structure, walkway_lower - 2, col)

        tree_rows = range(park_top, min(height - 2, park_top + park_height + 1))
        tree_cols = range(6, width - 6, 8)
        self._scatter_trees(structure, rows=tree_rows, cols=tree_cols)

        return structure

    def _register_connections(self):
        self.register_portal(
            (self._gate_row_top, 0),
            "home",
            "home_east_top",
        )
        self.register_portal(
            (self._gate_row_bottom, 0),
            "home",
            "home_east_bottom",
        )

        self.register_entry_point(
            "city_west_top",
            (self._gate_row_top, 1),
        )
        self.register_entry_point(
            "city_west_bottom",
            (self._gate_row_bottom, 1),
        )

        # Fire Station doors (top-left building, door_cols at fire_left+6 and fire_left+11)
        # Door is at row fire_top + height - 1 = 7
        fire_left = 4
        fire_door_row = 7
        self.register_portal(
            (fire_door_row, fire_left + 6),
            "fire_station",
            "fire_station_entry",
        )
        self.register_portal(
            (fire_door_row + 1, fire_left + 6),
            "fire_station",
            "fire_station_entry",
        )
        self.register_portal(
            (fire_door_row, fire_left + 11),
            "fire_station",
            "fire_station_entry",
        )
        self.register_portal(
            (fire_door_row + 1, fire_left + 11),
            "fire_station",
            "fire_station_entry",
        )
        self.register_entry_point(
            "city_fire_station",
            (fire_door_row + 1, fire_left + 8),
        )

        # Hospital door (top-right building)
        hospital_left = self.width - 4 - 18
        hospital_door_col = hospital_left + 9  # center of door
        hospital_door_row = 7
        self.register_portal(
            (hospital_door_row, hospital_door_col),
            "hospital",
            "hospital_entry",
        )
        self.register_portal(
            (hospital_door_row + 1, hospital_door_col),
            "hospital",
            "hospital_entry",
        )
        self.register_entry_point(
            "city_hospital",
            (hospital_door_row + 1, hospital_door_col),
        )

        # Library door (mid-left building)
        library_left = 5
        library_door_col = library_left + 7  # center of door
        library_door_row = 14  # walkway_mid + 1 + 4 height
        self.register_portal(
            (library_door_row, library_door_col),
            "library",
            "library_entry",
        )
        self.register_portal(
            (library_door_row + 1, library_door_col),
            "library",
            "library_entry",
        )
        self.register_entry_point(
            "city_library",
            (library_door_row + 1, library_door_col),
        )

        # Market door (mid-right building)
        market_left = self.width - 28
        market_door_col = market_left + 10  # door_cols=[market_left + 10]
        market_door_row = 17  # walkway_mid + 2 + 5 height
        self.register_portal(
            (market_door_row, market_door_col),
            "market",
            "market_entry",
        )
        self.register_portal(
            (market_door_row + 1, market_door_col),
            "market",
            "market_entry",
        )
        self.register_entry_point(
            "city_market",
            (market_door_row + 1, market_door_col),
        )

        # City Hall door (center top building)
        hall_left = self.width // 2 - 12
        hall_door_col = hall_left + 11  # center of door (door_cols=[hall_left + 11, hall_left + 12])
        hall_door_row = 7
        self.register_portal(
            (hall_door_row, hall_door_col),
            "city_hall",
            "cityhall_entry",
        )
        self.register_portal(
            (hall_door_row + 1, hall_door_col),
            "city_hall",
            "cityhall_entry",
        )
        self.register_entry_point(
            "city_cityhall",
            (hall_door_row + 1, hall_door_col),
        )
        # Dungeon entrance on the east (right) side of the city
        dungeon_row = self.height // 2
        dungeon_col = self.width - 1
        self.register_portal(
            (dungeon_row, dungeon_col),
            "dungeon",
            "dungeon_entry",
        )
        self.register_entry_point(
            "city_dungeon_east",
            (dungeon_row, self.width - 2),
        )
        # Also support returning from west-side dungeon exit (left portal inside dungeon)
        self.register_entry_point(
            "city_dungeon_west",
            (dungeon_row, self.width - 2),
        )

    @staticmethod
    def _write_text(structure, row, col, text, max_width):
        rows = len(structure)
        cols = len(structure[0])
        if not (1 <= row < rows - 1):
            return
        start_col = max(1, col)
        available = min(cols - 1 - start_col, max_width)
        if available <= 0:
            return
        trimmed = text[:available]
        for idx, char in enumerate(trimmed):
            structure[row][start_col + idx] = char

    @staticmethod
    def _draw_building(
        structure,
        top,
        left,
        height,
        width,
        label="",
        door_cols=None,
        wall_char="#",
        fill_char="▦",
        window_rows=None,
        window_char="□",
        roof=False,
        awning=False,
    ):
        rows = len(structure)
        cols = len(structure[0])
        top = max(1, top)
        left = max(1, left)
        bottom = min(rows - 2, top + height - 1)
        right = min(cols - 2, left + width - 1)
        for r in range(top, bottom + 1):
            for c in range(left, right + 1):
                if r in (top, bottom) or c in (left, right):
                    structure[r][c] = wall_char
                else:
                    structure[r][c] = fill_char
        if label:
            label_row = min(bottom - 1, top + 1)
            max_width = max(1, right - left - 1)
            City._write_text(structure, label_row, left + 1, label, max_width)
        if door_cols:
            door_row = bottom
            for dc in door_cols:
                if left < dc < right:
                    structure[door_row][dc] = " "
                    if door_row - 1 > top:
                        structure[door_row - 1][dc] = "|"
        if window_rows:
            for offset in window_rows:
                target_row = top + offset
                if target_row >= bottom:
                    continue
                for c in range(left + 2, right - 1, 3):
                    structure[target_row][c] = window_char
        if roof and top > 1:
            ridge = (left + right) // 2
            for offset in range(0, right - left + 1):
                col = left + offset
                char = "╱" if col <= ridge else "╲"
                structure[top - 1][col] = char
            structure[top - 1][ridge] = "▲"
        if awning and bottom + 1 < rows - 1:
            pattern = ["╳", "╱"]
            for idx, c in enumerate(range(left + 1, right)):
                structure[bottom + 1][c] = pattern[idx % len(pattern)]

    @staticmethod
    def _draw_hospital_cross(structure, center_row, center_col):
        rows = len(structure)
        cols = len(structure[0])
        if not (1 < center_row < rows - 1 and 1 < center_col < cols - 1):
            return
        structure[center_row][center_col] = "+"

    @staticmethod
    def _decorate_park(structure, top, left, height, width):
        rows = len(structure)
        cols = len(structure[0])
        top = max(1, top)
        left = max(1, left)
        bottom = min(rows - 2, top + height - 1)
        right = min(cols - 2, left + width - 1)
        for r in range(top, bottom + 1):
            for c in range(left, right + 1):
                structure[r][c] = "~" if (r + c) % 2 == 0 else "`"
        center_row = (top + bottom) // 2
        center_col = (left + right) // 2
        structure[center_row][center_col] = "O"
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if top <= center_row + dr <= bottom and left <= center_col + dc <= right:
                structure[center_row + dr][center_col + dc] = "o"
        bench_row = min(bottom - 1, center_row + 1)
        for offset in range(3):
            if left + 1 + offset < right:
                structure[bench_row][left + 1 + offset] = "="

    @staticmethod
    def _draw_plaza(structure, top, left, height, width):
        rows = len(structure)
        cols = len(structure[0])
        top = max(2, top)
        left = max(2, left)
        bottom = min(rows - 3, top + height - 1)
        right = min(cols - 3, left + width - 1)
        for r in range(top, bottom + 1):
            for c in range(left, right + 1):
                if r in (top, bottom) or c in (left, right):
                    structure[r][c] = "╂"
                else:
                    structure[r][c] = "░" if (r + c) % 2 == 0 else "▒"
        statue_row = (top + bottom) // 2
        statue_col = (left + right) // 2
        structure[statue_row][statue_col] = "♘"
        for offset in (-2, 0, 2):
            if left < statue_col + offset < right:
                structure[top][statue_col + offset] = "✦"

    @staticmethod
    def _draw_boulevard(structure, row):
        rows = len(structure)
        cols = len(structure[0])
        if not (1 <= row < rows - 1):
            return
        for col in range(1, cols - 1):
            structure[row][col] = "═"

    @staticmethod
    def _connect_vertical_path(structure, start_row, end_row, col, road_row=None, overwrite=False):
        rows = len(structure)
        cols = len(structure[0])
        if not (1 <= col < cols - 1):
            return
        step = 1 if end_row >= start_row else -1
        for row in range(start_row, end_row + step, step):
            if not (1 <= row < rows - 1):
                continue
            current = structure[row][col]
            if road_row is not None and row == road_row:
                structure[row][col] = "╫"
                continue
            if current in {" ", "▦"} or overwrite:
                structure[row][col] = "▦"

    @staticmethod
    def _place_lamp(structure, row, col):
        rows = len(structure)
        cols = len(structure[0])
        if not (1 <= row < rows - 1 and 1 <= col < cols - 1):
            return
        if structure[row][col] != " ":
            return
        structure[row][col] = "┆"
        if row + 1 < rows - 1 and structure[row + 1][col] == " ":
            structure[row + 1][col] = "•"

    @staticmethod
    def _lay_walkway(structure, row):
        cols = len(structure[0])
        if row <= 0 or row >= len(structure) - 1:
            return
        for col in range(2, cols - 2):
            if structure[row][col] == " ":
                structure[row][col] = "▦"

    @staticmethod
    def _scatter_trees(structure, rows, cols):
        max_r = len(structure)
        max_c = len(structure[0])
        for r in rows:
            if r <= 1 or r >= max_r - 1:
                continue
            for c in cols:
                if 1 < c < max_c - 1 and structure[r][c] == " ":
                    structure[r][c] = "♣"

    @staticmethod
    def _reinforce_border(structure):
        rows = len(structure)
        cols = len(structure[0])
        for col in range(cols):
            structure[0][col] = UTF8["horizontal_line"]
            structure[rows - 1][col] = UTF8["horizontal_line"]
        for row in range(rows):
            structure[row][0] = UTF8["vertical_line"]
            structure[row][cols - 1] = UTF8["vertical_line"]
        structure[0][0] = UTF8["top_left_corner"]
        structure[0][cols - 1] = UTF8["top_right_corner"]
        structure[rows - 1][0] = UTF8["bottom_left_corner"]
        structure[rows - 1][cols - 1] = UTF8["bottom_right_corner"]


