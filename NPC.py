from dataclasses import dataclass

@dataclass
class NPC:
    name: str
    area: str
    row: int
    col: int
    part: int = 0  # dialogue progression

    def position(self):
        return (self.row, self.col)
