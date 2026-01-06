
#Copyright (c) 2025 Marlon Fehr


from dataclasses import dataclass

@dataclass
class NPC:
    name: str
    area: str
    row: int
    col: int
    part: int = 0  # dialogue progression
    glyph: str = 'N'  # map marker for rendering/blink
    quest: str = 'start'

    def position(self):
        return (self.row, self.col)
