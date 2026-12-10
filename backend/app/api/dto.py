"""Shapes of the data exchanged with the frontend."""

from pydantic import BaseModel, ConfigDict, Field

from app.game.game import Game, GameStatus

# --- Requests -------------------------------------------------------------------


class JoinRequest(BaseModel):
    # Strip spaces before validating, so a name made only of spaces is refused.
    model_config = ConfigDict(str_strip_whitespace=True)

    player_name: str = Field(min_length=1, max_length=20)


class PlayerActionRequest(BaseModel):
    """Any action done by a player. The token proves who the player is."""

    player_token: str


# --- Responses --------------------------------------------------------------------


class JoinResponse(BaseModel):
    game_code: str
    player_id: str
    player_token: str  # Secret: only sent to this player, never in the game state.


class SquareState(BaseModel):
    index: int
    name: str
    price: int | None
    rent: int | None
    owner_id: str | None


class PlayerState(BaseModel):
    id: str
    name: str
    money: int
    position: int
    is_bankrupt: bool


class GameState(BaseModel):
    """Everything a player needs to display the game. Sent to everyone after each action."""

    code: str
    status: GameStatus
    host_id: str
    current_player_id: str
    winner_id: str | None
    players: list[PlayerState]
    board: list[SquareState]
    events: list[str]


def to_game_state(game: Game) -> GameState:
    return GameState(
        code=game.code,
        status=game.status,
        host_id=game.host_id,
        current_player_id=game.current_player.id,
        winner_id=game.winner_id,
        players=[
            PlayerState(
                id=player.id,
                name=player.name,
                money=player.money,
                position=player.position,
                is_bankrupt=player.is_bankrupt,
            )
            for player in game.players
        ],
        board=[
            SquareState(
                index=index,
                name=square.name,
                price=square.price,
                rent=square.rent,
                owner_id=game.owners.get(index),
            )
            for index, square in enumerate(game.board)
        ],
        events=game.events,
    )
