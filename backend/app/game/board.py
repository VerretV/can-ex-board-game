from dataclasses import dataclass


@dataclass(frozen=True)
class Square:
    """A square of the board. A square with a price is a property."""

    name: str
    price: int | None = None
    rent: int | None = None

    @property
    def is_property(self) -> bool:
        return self.price is not None


# The board is fixed and circular: after the last square, players go back to index 0.
# Rent equals price so that games end: with a low rent, the salary keeps everyone alive.
BOARD: list[Square] = [
    Square("Départ"),
    Square("Rue des Érables", price=60, rent=60),
    Square("Avenue du Lac", price=80, rent=80),
    Square("Repos"),
    Square("Boulevard Champlain", price=100, rent=100),
    Square("Rue Saint-Jean", price=120, rent=120),
    Square("Place du Marché", price=140, rent=140),
    Square("Parc"),
    Square("Chemin du Roy", price=160, rent=160),
    Square("Rue du Port", price=180, rent=180),
    Square("Avenue Cartier", price=200, rent=200),
    Square("Repos"),
    Square("Boulevard Laurier", price=240, rent=240),
    Square("Rue Sherbrooke", price=280, rent=280),
    Square("Parc"),
    Square("Grande Allée", price=350, rent=350),
]
