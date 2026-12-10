import asyncio

import pytest
from fastapi import WebSocketDisconnect
from starlette.websockets import WebSocketDisconnected

from app.api.connections import ConnectionManager
from app.api.dto import to_game_state
from app.game.game import Game, Player


class FakeWebSocket:
    """Stands in for a real WebSocket: records the messages, or raises `error` when sending."""

    def __init__(self, error: Exception | None = None) -> None:
        self.error = error
        self.messages: list[str] = []

    async def accept(self) -> None:
        pass

    async def send_text(self, message: str) -> None:
        if self.error is not None:
            raise self.error
        self.messages.append(message)


def a_game_state():
    game = Game(code="ABCD", host_id="alice")
    game.add_player(Player(id="alice", name="Alice"))
    return to_game_state(game)


async def connect_and_broadcast(manager: ConnectionManager, *websockets: FakeWebSocket) -> None:
    for websocket in websockets:
        await manager.connect("ABCD", websocket)
    await manager.broadcast("ABCD", a_game_state())


@pytest.mark.parametrize(
    "error",
    [
        WebSocketDisconnect(code=1006),  # Lost network.
        WebSocketDisconnected("Cannot call send once a close message has been sent."),
    ],
)
def test_a_broken_socket_does_not_block_the_others(error: Exception):
    manager = ConnectionManager()
    broken, healthy = FakeWebSocket(error), FakeWebSocket()

    asyncio.run(connect_and_broadcast(manager, broken, healthy))

    assert len(healthy.messages) == 1
    assert manager.sockets_by_game["ABCD"] == [healthy]


def test_an_unexpected_error_is_not_hidden():
    manager = ConnectionManager()
    buggy = FakeWebSocket(ValueError("a real bug"))

    with pytest.raises(ValueError):
        asyncio.run(connect_and_broadcast(manager, buggy))


def test_disconnecting_a_socket_already_removed_does_nothing():
    manager = ConnectionManager()
    websocket = FakeWebSocket()
    asyncio.run(manager.connect("ABCD", websocket))

    manager.disconnect("ABCD", websocket)
    manager.disconnect("ABCD", websocket)

    assert manager.sockets_by_game["ABCD"] == []
