import random
import string
import uuid

from app.game.game import Game, Player


class GameStore:
    """Keeps games and player tokens in memory. Data is lost when the server restarts."""

    def __init__(self) -> None:
        self.games: dict[str, Game] = {}
        self.player_ids_by_token: dict[str, str] = {}

    def create_game(self, host_name: str) -> tuple[Game, Player, str]:
        """Create a game and add its host. Return the game, the host and their token."""
        host = Player(id=uuid.uuid4().hex, name=host_name)
        game = Game(code=self._new_game_code(), host_id=host.id)
        self.games[game.code] = game
        token = self._register_player(game, host)
        return game, host, token

    def get_game(self, code: str) -> Game | None:
        return self.games.get(code.upper())

    def join_game(self, game: Game, name: str) -> tuple[Player, str]:
        """Add a new player to the game. Return the player and their secret token."""
        player = Player(id=uuid.uuid4().hex, name=name)
        token = self._register_player(game, player)
        return player, token

    def _register_player(self, game: Game, player: Player) -> str:
        """Add the player to the game (rules may refuse), then give them a token."""
        game.add_player(player)
        token = uuid.uuid4().hex
        self.player_ids_by_token[token] = player.id
        return token

    def get_player_id(self, token: str) -> str | None:
        return self.player_ids_by_token.get(token)

    def _new_game_code(self) -> str:
        """A short code that is easy to share, e.g. 'KXQF'."""
        while True:
            code = "".join(random.choices(string.ascii_uppercase, k=4))
            if code not in self.games:
                return code


game_store = GameStore()
