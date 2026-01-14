# Copyright (c) 2025 Marlon Fehr

from Home import UTF8


class Player:
    _ITEM_COLUMNS = 10
    _ITEM_ROWS = 4
    _PET_COLUMNS = 2
    _PET_ROWS = 2
    _MIN_SLOT_WIDTH = 12
    _MAX_SLOT_WIDTH = 18

    def __init__(self, name, score=0):
        self.name = name
        self.score = score
        # Initialize instance-specific inventories (not class variables)
        self._pet_inventory = []
        self._item_inventory = []
        # Initialize quest system
        from Quests import QuestSystem
        self.quest_system = QuestSystem()

    def update_score(self, points):
        self.score += points

    def add_pet(self, pet):
        """Add a pet to the player's pet inventory (maximum 4 pets)."""
        if len(self._pet_inventory) < 4:
            self._pet_inventory.append(pet)
            
            # Apply any AllStatItems (passive fire station items) to the newly added pet
            try:
                from Items import AllStatItem, Item
                for item in self._item_inventory:
                    # Check if item is an actual Item object (not string) and is an AllStatItem
                    if isinstance(item, Item) and isinstance(item, AllStatItem):
                        result = item.apply_to_pet(pet)
            except Exception as e:
                pass  # Silently handle if items can't be applied
            
            return True
        return False  # Pet inventory is full
    
    def remove_pet(self, index):
        """Remove a pet from the player's pet inventory by index."""
        if 0 <= index < len(self._pet_inventory):
            return self._pet_inventory.pop(index)
        return None
    
    def get_pets(self):
        """Get all pets in the player's inventory."""
        return self._pet_inventory

    def get_first_living_pet(self):
        """Return the first pet spirit that is still alive, if any."""
        try:
            from PetSpirit import PetSpirit
        except Exception:
            PetSpirit = None

        for pet in self._pet_inventory:
            if PetSpirit and isinstance(pet, PetSpirit) and pet.is_alive():
                return pet
        return None

    def __str__(self):
        return f"Player: {self.name}, Score: {self.score}"

    def open_inventory(self, extra_grid: tuple | None = None):
        """Pretty-print the player's item and pet inventories.

        If `extra_grid` is provided as a (rows, cols) tuple, render an
        additional boxed grid of that size placed to the right/bottom of the
        printed inventory output (approximate bottom-right placement).
        """
        item_section = self._build_inventory_section(
            title="Items",
            entries=self._item_inventory,
            rows=self._ITEM_ROWS,
            cols=self._ITEM_COLUMNS,
        )
        pet_section = self._build_inventory_section(
            title="Pets",
            entries=self._pet_inventory,
            rows=self._PET_ROWS,
            cols=self._PET_COLUMNS,
        )

        # Compose full inventory text so we can align the extra grid
        item_lines = item_section.splitlines()
        pet_lines = pet_section.splitlines()
        full_lines = []
        full_lines.extend(item_lines)
        full_lines.append("")
        full_lines.extend(pet_lines)

      
        print()
        for ln in full_lines:
            print(ln)

        # If an extra grid is requested, render a simple boxed grid and
        # attempt to align it to the right of the inventory printing.
        if extra_grid:
            erows, ecols = extra_grid
            # build the extra box text
            slot_w = 3
            inner_w = ecols * (slot_w + 2) + (ecols - 1)
            horizontal = UTF8["horizontal_line"]
            vertical = UTF8["vertical_line"]
            top = f"{UTF8['top_left_corner']}{horizontal * inner_w}{UTF8['top_right_corner']}"
            bottom = f"{UTF8['bottom_left_corner']}{horizontal * inner_w}{UTF8['bottom_right_corner']}"
            grid_lines = [top]
            for r in range(erows):
                slots = [" " * slot_w for _ in range(ecols)]
                row_line = vertical + vertical.join(f" {s} " for s in slots) + vertical
                grid_lines.append(row_line)
            grid_lines.append(bottom)

            # determine indentation: align to right of the widest inventory line
            widest = max((len(s) for s in full_lines), default=0)
            extra_w = max((len(s) for s in grid_lines), default=0)
            indent = max(0, widest - extra_w + 4)
            pad = " " * indent
            print()
            for ln in grid_lines:
                print(pad + ln)

    @classmethod
    def _build_inventory_section(cls, title, entries, rows, cols):
        total_slots = rows * cols
        prepared = [str(entry) for entry in entries[:total_slots]]
        if len(prepared) < total_slots:
            prepared.extend(["Empty"] * (total_slots - len(prepared)))

        slot_width = cls._determine_slot_width(prepared)
        inner_width = cols * (slot_width + 2) + (cols - 1)

        horizontal = UTF8["horizontal_line"]
        vertical = UTF8["vertical_line"]
        top_border = f"{UTF8['top_left_corner']}{horizontal * inner_width}{UTF8['top_right_corner']}"
        bottom_border = f"{UTF8['bottom_left_corner']}{horizontal * inner_width}{UTF8['bottom_right_corner']}"

        lines = [title.center(inner_width + 2), top_border]
        for row_idx in range(rows):
            row_entries = prepared[row_idx * cols:(row_idx + 1) * cols]
            formatted_slots = [
                f" {cls._format_slot_text(label, slot_width)} "
                for label in row_entries
            ]
            row_line = vertical + vertical.join(formatted_slots) + vertical
            lines.append(row_line)
        lines.append(bottom_border)

        return "\n".join(lines)

    @classmethod
    def _determine_slot_width(cls, labels):
        longest = max((len(label) for label in labels), default=cls._MIN_SLOT_WIDTH)
        width = max(cls._MIN_SLOT_WIDTH, min(cls._MAX_SLOT_WIDTH, longest))
        return width

    @staticmethod
    def _format_slot_text(label, width):
        trimmed = label[:width]
        return trimmed.ljust(width)
    # for reference(".\.specstory\history\2025-11-27_14-33Z-creating-an-inventory-display-function-for-player-class.md")
