from fastapi import WebSocket, WebSocketDisconnect
from starlette.websockets import WebSocketDisconnected

from app.api.dto import GameState


class ConnectionManager:
    """Keeps the open WebSockets of each game, to push the new state to every player."""

    def __init__(self) -> None:
        self.sockets_by_game: dict[str, list[WebSocket]] = {}

    async def connect(self, game_code: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self.sockets_by_game.setdefault(game_code, []).append(websocket)

    def disconnect(self, game_code: str, websocket: WebSocket) -> None:
        # The socket may already be gone: broadcast() removes the sockets that fail.
        sockets = self.sockets_by_game.get(game_code, [])
        if websocket in sockets:
            sockets.remove(websocket)

    async def broadcast(self, game_code: str, state: GameState) -> None:
        """Send the state to every player. A dead socket must not block the others."""
        message = state.model_dump_json()
        # Loop over a copy: removing an item from a list while looping over it skips the next
        # item. The list changes when a dead socket is removed below, or during the `await`
        # when another player connects or leaves.
        for websocket in list(self.sockets_by_game.get(game_code, [])):
            try:
                await websocket.send_text(message)
            except (WebSocketDisconnect, WebSocketDisconnected):
                # The connection is broken: lost network (WebSocketDisconnect) or socket already
                # closed (WebSocketDisconnected). The action already succeeded and must not fail.
                self.disconnect(game_code, websocket)


connection_manager = ConnectionManager()
