from dataclasses import dataclass, field
from enum import StrEnum

from app.game.board import BOARD, Square
from app.game.rules import DICE_FACES, MAX_PLAYERS, MIN_PLAYERS, SALARY, STARTING_MONEY


class GameError(Exception):
    """An action that is not allowed by the rules (e.g. playing out of turn)."""


class GameStatus(StrEnum):
    WAITING = "waiting"
    PLAYING = "playing"
    FINISHED = "finished"


@dataclass
class Player:
    id: str
    name: str
    money: int = STARTING_MONEY
    position: int = 0
    is_bankrupt: bool = False


@dataclass
class Game:
    code: str
    host_id: str  # The player who created the game. Only the host can start it.
    board: list[Square] = field(default_factory=lambda: BOARD)
    players: list[Player] = field(default_factory=list)
    status: GameStatus = GameStatus.WAITING
    current_player_index: int = 0
    owners: dict[int, str] = field(default_factory=dict)  # square index -> player id
    events: list[str] = field(default_factory=list)
    winner_id: str | None = None

    # --- Lobby -------------------------------------------------------------

    def has_player(self, player_id: str) -> bool:
        return any(player.id == player_id for player in self.players)

    def add_player(self, player: Player) -> None:
        if self.status != GameStatus.WAITING:
            raise GameError("La partie a déjà commencé.")
        if len(self.players) >= MAX_PLAYERS:
            raise GameError(f"La partie est pleine ({MAX_PLAYERS} joueurs maximum).")
        self.players.append(player)
        self.events.append(f"{player.name} rejoint la partie.")

    def start(self, player_id: str) -> None:
        if self.status != GameStatus.WAITING:
            raise GameError("La partie a déjà commencé.")
        if player_id != self.host_id:
            raise GameError("Seul le créateur de la partie peut la démarrer.")
        if len(self.players) < MIN_PLAYERS:
            raise GameError(f"Il faut au moins {MIN_PLAYERS} joueurs.")
        self.status = GameStatus.PLAYING
        self.events.append(f"La partie commence. {self.current_player.name} joue en premier.")

    # --- Turn --------------------------------------------------------------

    @property
    def current_player(self) -> Player:
        return self.players[self.current_player_index]

    def play_turn(self, player_id: str, dice_roll: int) -> None:
        """Move the current player by `dice_roll` squares and apply the landing square.

        The dice value is a parameter (not rolled here) so tests can choose it.
        """
        if not 1 <= dice_roll <= DICE_FACES:
            # A bug in the caller, not a player breaking a rule: hence not a GameError.
            raise ValueError(f"Invalid dice roll: {dice_roll}")
        if self.status != GameStatus.PLAYING:
            raise GameError("La partie n'est pas en cours.")
        player = self.current_player
        if player.id != player_id:
            raise GameError("Ce n'est pas ton tour.")

        self._move(player, dice_roll)
        self._resolve_landing(player)

        if self.status == GameStatus.PLAYING:
            self._go_to_next_player()

    def _move(self, player: Player, dice_roll: int) -> None:
        new_position = (player.position + dice_roll) % len(self.board)
        passed_start = player.position + dice_roll >= len(self.board)
        player.position = new_position

        square = self.board[new_position]
        self.events.append(f"{player.name} lance un {dice_roll} et arrive sur {square.name}.")

        if passed_start:
            player.money += SALARY
            self.events.append(f"{player.name} passe par le départ et reçoit {SALARY} $.")

    def _resolve_landing(self, player: Player) -> None:
        square = self.board[player.position]
        if not square.is_property:
            return

        owner_id = self.owners.get(player.position)
        if owner_id is None:
            self._buy(player, square)
        elif owner_id != player.id:
            self._pay_rent(player, square, self._find_player(owner_id))
        # If the player already owns the property, nothing happens.

    def _buy(self, player: Player, square: Square) -> None:
        assert square.price is not None
        if player.money < square.price:
            self.events.append(f"{player.name} n'a pas assez d'argent pour acheter {square.name}.")
            return
        player.money -= square.price
        self.owners[player.position] = player.id
        self.events.append(f"{player.name} achète {square.name} pour {square.price} $.")

    def _pay_rent(self, player: Player, square: Square, owner: Player) -> None:
        assert square.rent is not None
        if player.money < square.rent:
            self._go_bankrupt(player, creditor=owner)
            return
        player.money -= square.rent
        owner.money += square.rent
        self.events.append(f"{player.name} paie {square.rent} $ de loyer à {owner.name}.")

    def _go_bankrupt(self, player: Player, creditor: Player) -> None:
        """The player gives all their money to the creditor and leaves the game."""
        creditor.money += player.money
        player.money = 0
        player.is_bankrupt = True
        self.owners = {
            index: owner_id for index, owner_id in self.owners.items() if owner_id != player.id
        }
        self.events.append(f"{player.name} ne peut pas payer le loyer et fait faillite.")

        players_left = [p for p in self.players if not p.is_bankrupt]
        if len(players_left) == 1:
            winner = players_left[0]
            self.winner_id = winner.id
            self.status = GameStatus.FINISHED
            self.events.append(f"{winner.name} remporte la partie !")

    def _go_to_next_player(self) -> None:
        """Give the turn to the next player who is not bankrupt."""
        while True:
            self.current_player_index = (self.current_player_index + 1) % len(self.players)
            if not self.current_player.is_bankrupt:
                return

    def _find_player(self, player_id: str) -> Player:
        for player in self.players:
            if player.id == player_id:
                return player
        # Owners are always players of the game: reaching this line is a bug, not a broken rule.
        raise ValueError(f"Unknown player: {player_id}")
