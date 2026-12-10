import pytest
from fastapi import WebSocketDisconnect
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def create_game(name: str = "Alice") -> dict:
    response = client.post("/api/games", json={"player_name": name})
    assert response.status_code == 201
    return response.json()


def join_game(code: str, name: str = "Bob") -> dict:
    response = client.post(f"/api/games/{code}/players", json={"player_name": name})
    assert response.status_code == 201
    return response.json()


def test_create_and_join_game():
    host = create_game()
    join_game(host["game_code"])

    state = client.get(f"/api/games/{host['game_code']}").json()

    assert [player["name"] for player in state["players"]] == ["Alice", "Bob"]
    assert state["status"] == "waiting"
    assert state["host_id"] == host["player_id"]


def test_game_state_never_contains_tokens():
    host = create_game()

    response = client.get(f"/api/games/{host['game_code']}")

    assert host["player_token"] not in response.text


def test_unknown_game_returns_404():
    assert client.get("/api/games/ZZZZ").status_code == 404


def test_playing_out_of_turn_returns_400():
    host = create_game()
    guest = join_game(host["game_code"])
    code = host["game_code"]
    client.post(f"/api/games/{code}/start", json={"player_token": host["player_token"]})

    response = client.post(
        f"/api/games/{code}/turns", json={"player_token": guest["player_token"]}
    )

    assert response.status_code == 400


def test_unknown_token_returns_401():
    host = create_game()

    response = client.post(f"/api/games/{host['game_code']}/start", json={"player_token": "fake"})

    assert response.status_code == 401


def test_token_from_another_game_returns_403():
    host = create_game()
    join_game(host["game_code"])
    other_game = create_game("Mallory")

    response = client.post(
        f"/api/games/{host['game_code']}/start", json={"player_token": other_game["player_token"]}
    )

    assert response.status_code == 403


def test_name_made_of_spaces_is_refused():
    response = client.post("/api/games", json={"player_name": "   "})

    assert response.status_code == 422


def test_name_is_stripped():
    host = create_game("  Alice  ")

    state = client.get(f"/api/games/{host['game_code']}").json()

    assert state["players"][0]["name"] == "Alice"


def test_players_receive_updates_through_websocket():
    host = create_game()
    code = host["game_code"]

    with client.websocket_connect(f"/api/games/{code}/ws") as websocket:
        initial_state = websocket.receive_json()
        join_game(code, "Bob")
        state_after_join = websocket.receive_json()

    assert len(initial_state["players"]) == 1
    assert len(state_after_join["players"]) == 2


def test_websocket_of_unknown_game_is_closed_with_4404():
    # The frontend relies on this code to tell "game not found" from "network lost".
    with client.websocket_connect("/api/games/ZZZZ/ws") as websocket:
        with pytest.raises(WebSocketDisconnect) as closed:
            websocket.receive_json()

    assert closed.value.code == 4404
