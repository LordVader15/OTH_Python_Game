from Home import UTF8


class Player:
    _pet_inventory = []
    _item_inventory = []

    _ITEM_COLUMNS = 10
    _ITEM_ROWS = 4
    _PET_COLUMNS = 2
    _PET_ROWS = 2
    _MIN_SLOT_WIDTH = 8
    _MAX_SLOT_WIDTH = 18

    def __init__(self, name, score=0):
        self.name = name
        self.score = score

    def update_score(self, points):
        self.score += points

    def __str__(self):
        return f"Player: {self.name}, Score: {self.score}"

    def open_inventory(self):
        """Pretty-print the player's item and pet inventories."""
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

        print()  # small spacer for readability
        print(item_section)
        print()
        print(pet_section)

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
