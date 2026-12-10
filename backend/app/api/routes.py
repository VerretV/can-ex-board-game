import random

from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect

from app.api.connections import connection_manager
from app.api.dto import (
    GameState,
    JoinRequest,
    JoinResponse,
    PlayerActionRequest,
    to_game_state,
)
from app.api.game_store import game_store
from app.game.game import Game
from app.game.rules import DICE_FACES

router = APIRouter(prefix="/api/games", tags=["games"])

# WebSocket close code sent when the game does not exist (4000-4999 are free for apps).
# Same value in frontend/src/useGameState.ts.
GAME_NOT_FOUND_CLOSE_CODE = 4404


# --- Helpers ------------------------------------------------------------------------


def find_game(code: str) -> Game:
    game = game_store.get_game(code)
    if game is None:
        raise HTTPException(status_code=404, detail="Partie introuvable.")
    return game


def find_player_id(game: Game, token: str) -> str:
    """Return the id of the player who owns this token, if they are in this game."""
    player_id = game_store.get_player_id(token)
    if player_id is None:
        raise HTTPException(status_code=401, detail="Joueur inconnu.")
    # Tokens are global: a valid token from another game must not act on this one.
    if not game.has_player(player_id):
        raise HTTPException(status_code=403, detail="Tu ne fais pas partie de cette partie.")
    return player_id


async def broadcast_state(game: Game) -> GameState:
    state = to_game_state(game)
    await connection_manager.broadcast(game.code, state)
    return state


# --- Routes ---------------------------------------------------------------------------
# GameError (a broken rule) is turned into an HTTP 400 in main.py.


@router.post("", status_code=201)
async def create_game(request: JoinRequest) -> JoinResponse:
    game, host, token = game_store.create_game(request.player_name)
    return JoinResponse(game_code=game.code, player_id=host.id, player_token=token)


@router.get("/{code}")
def get_game(code: str) -> GameState:
    return to_game_state(find_game(code))


@router.post("/{code}/players", status_code=201)
async def join_game(code: str, request: JoinRequest) -> JoinResponse:
    game = find_game(code)
    player, token = game_store.join_game(game, request.player_name)
    await broadcast_state(game)
    return JoinResponse(game_code=game.code, player_id=player.id, player_token=token)


@router.post("/{code}/start")
async def start_game(code: str, request: PlayerActionRequest) -> GameState:
    game = find_game(code)
    game.start(find_player_id(game, request.player_token))
    return await broadcast_state(game)


@router.post("/{code}/turns")
async def play_turn(code: str, request: PlayerActionRequest) -> GameState:
    game = find_game(code)
    player_id = find_player_id(game, request.player_token)
    dice_roll = random.randint(1, DICE_FACES)
    game.play_turn(player_id, dice_roll)
    return await broadcast_state(game)


@router.websocket("/{code}/ws")
async def game_updates(websocket: WebSocket, code: str) -> None:
    """Sends the game state on connection, then after every action."""
    game = game_store.get_game(code)
    if game is None:
        # Accept first: closing before accepting is seen by browsers as a generic failure (1006),
        # not as our 4404, and the frontend could not tell "game not found" from "network lost".
        await websocket.accept()
        await websocket.close(code=GAME_NOT_FOUND_CLOSE_CODE)
        return

    await connection_manager.connect(game.code, websocket)
    try:
        await websocket.send_text(to_game_state(game).model_dump_json())
        while True:
            await websocket.receive_text()  # Wait until the client disconnects.
    except WebSocketDisconnect:
        pass  # The player closed the tab: a normal way to end.
    finally:
        # Whatever happened, stop sending updates to this socket.
        connection_manager.disconnect(game.code, websocket)
