"""Monster data and predictable grid movement for the adventure game."""

import random


class WanderingMonster:
    """A monster with a grid position, type, color, and hit points."""

    def __init__(self, x, y, monster_type, color, hp):
        self.x = int(x)
        self.y = int(y)
        self.monster_type = str(monster_type)
        self.color = tuple(color)
        self.hp = int(hp)

    @classmethod
    def random_spawn(cls, occupied, forbidden, grid_w, grid_h):
        """Choose a random open coordinate and create a randomly typed monster."""
        spaces = [(x, y) for x in range(grid_w) for y in range(grid_h)
                  if (x, y) not in occupied and (x, y) not in forbidden]
        if not spaces:
            return None
        x, y = random.choice(spaces)
        monster_type = random.choice(["Goblin", "Orc", "Dragon"])
        if monster_type == "Goblin":
            color, hp = (0, 255, 0), random.randint(5, 10)
        elif monster_type == "Orc":
            color, hp = (255, 165, 0), random.randint(15, 25)
        else:
            color, hp = (255, 0, 0), random.randint(40, 60)
        return cls(x, y, monster_type, color, hp)

    @classmethod
    def from_dict(cls, data):
        """Create an instance from JSON-friendly monster data."""
        return cls(data["x"], data["y"], data["monster_type"],
                   data["color"], data["hp"])

    def to_dict(self):
        """Convert this monster to JSON-safe primitive values."""
        return {"x": self.x, "y": self.y, "monster_type": self.monster_type,
                "color": list(self.color), "hp": self.hp}



    def move(self, occupied, forbidden, grid_w, grid_h):
        """Attempt one randomly chosen adjacent step, or stay if blocked."""
        moves = [(0, -1), (0, 1), (-1, 0), (1, 0)]
        dx, dy = random.choice(moves)
        nx, ny = self.x + dx, self.y + dy
        if (0 <= nx < grid_w and 0 <= ny < grid_h
                and (nx, ny) not in occupied
                and (nx, ny) not in forbidden):
            self.x, self.y = nx, ny
            return True
        return False
