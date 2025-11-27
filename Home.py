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
        self._structure = self._build_structure(height, width)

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
    def __init__(self, height=10, width=32):
        self._stair_left = max(1, width // 2 - 1)
        self._stair_right = min(width - 2, self._stair_left + 1)
        entry_point = (height - 3, width // 2)
        super().__init__("Basement", height, width, entry_point=entry_point)
        self._register_connections()

    def _build_structure(self, height, width):
        structure = _empty_room(height, width)

        structure[0][self._stair_left] = UTF8["left_horizontal"]
        structure[0][self._stair_right] = UTF8["right_horizontal"]

        for idx, char in enumerate("Storage"[:width - 4]):
            structure[3][2 + idx] = char

        for idx, char in enumerate("Workshop"[:width - 4]):
            structure[5][2 + idx] = char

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
    def __init__(self, height=14, width=48):
        self._gate_row_top = max(1, height // 2 - 1)
        self._gate_row_bottom = min(height - 2, self._gate_row_top + 1)
        entry_point = (height // 2, 3)
        super().__init__("City", height, width, entry_point=entry_point)
        self._register_connections()

    def _build_structure(self, height, width):
        structure = _empty_room(height, width)

        structure[self._gate_row_top][0] = UTF8["top_vertical"]
        structure[self._gate_row_bottom][0] = UTF8["bottom_vertical"]

        road_row = height // 2
        for col in range(1, width - 1):
            if structure[road_row][col] == " ":
                structure[road_row][col] = "="

        skyline = "City Center"
        start_col = max(2, (width - len(skyline)) // 2)
        for idx, char in enumerate(skyline):
            if start_col + idx < width - 2:
                structure[1][start_col + idx] = char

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


