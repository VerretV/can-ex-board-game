import pytest

from app.game.board import Square
from app.game.game import Game, GameError, GameStatus, Player
from app.game.rules import SALARY, STARTING_MONEY

# A small board makes the tests easy to follow:
# 0 = start, 1 = property, 2 = empty, 3 = expensive property
TEST_BOARD = [
    Square("Départ"),
    Square("Rue A", price=100, rent=50),
    Square("Vide"),
    Square("Rue B", price=5000, rent=10),
]


def make_started_game(player_count: int = 2) -> Game:
    game = Game(code="TEST", host_id="p1", board=TEST_BOARD)
    for number in range(1, player_count + 1):
        game.add_player(Player(id=f"p{number}", name=f"Joueur {number}"))
    game.start("p1")
    return game


# --- Lobby ------------------------------------------------------------------


def test_only_host_can_start():
    game = Game(code="TEST", host_id="p1")
    game.add_player(Player(id="p1", name="Alice"))
    game.add_player(Player(id="p2", name="Bob"))

    with pytest.raises(GameError):
        game.start("p2")


def test_host_does_not_depend_on_player_order():
    game = Game(code="TEST", host_id="p2")
    game.add_player(Player(id="p1", name="Alice"))
    game.add_player(Player(id="p2", name="Bob"))

    with pytest.raises(GameError):
        game.start("p1")
    game.start("p2")

    assert game.status == GameStatus.PLAYING


def test_cannot_start_alone():
    game = Game(code="TEST", host_id="p1")
    game.add_player(Player(id="p1", name="Alice"))

    with pytest.raises(GameError):
        game.start("p1")


def test_cannot_join_full_game():
    game = Game(code="TEST", host_id="p1")
    for number in range(4):
        game.add_player(Player(id=f"p{number}", name=f"Joueur {number}"))

    with pytest.raises(GameError):
        game.add_player(Player(id="p5", name="Joueur 5"))


def test_cannot_join_started_game():
    game = make_started_game()

    with pytest.raises(GameError):
        game.add_player(Player(id="p3", name="Retardataire"))

    assert len(game.players) == 2


# --- Turns ------------------------------------------------------------------


def test_cannot_play_out_of_turn():
    game = make_started_game()

    with pytest.raises(GameError):
        game.play_turn("p2", dice_roll=1)


@pytest.mark.parametrize("dice_roll", [0, -1, 7])
def test_invalid_dice_roll_is_a_bug_not_a_rule(dice_roll: int):
    game = make_started_game()

    with pytest.raises(ValueError):
        game.play_turn("p1", dice_roll=dice_roll)


def test_turn_goes_to_next_player():
    game = make_started_game()

    game.play_turn("p1", dice_roll=2)

    assert game.current_player.id == "p2"


def test_landing_on_empty_square_does_nothing():
    game = make_started_game()

    game.play_turn("p1", dice_roll=2)

    assert game.players[0].position == 2
    assert game.players[0].money == STARTING_MONEY


# --- Buying and rent ----------------------------------------------------------


def test_landing_on_free_property_buys_it():
    game = make_started_game()

    game.play_turn("p1", dice_roll=1)

    assert game.owners[1] == "p1"
    assert game.players[0].money == STARTING_MONEY - 100


def test_cannot_buy_property_without_enough_money():
    game = make_started_game()

    game.play_turn("p1", dice_roll=3)  # Rue B costs 5000

    assert 3 not in game.owners
    assert game.players[0].money == STARTING_MONEY


def test_landing_on_other_players_property_pays_rent():
    game = make_started_game()
    game.play_turn("p1", dice_roll=1)  # p1 buys Rue A

    game.play_turn("p2", dice_roll=1)  # p2 lands on Rue A

    assert game.players[1].money == STARTING_MONEY - 50
    assert game.players[0].money == STARTING_MONEY - 100 + 50


def test_landing_on_own_property_does_nothing():
    game = make_started_game()
    game.play_turn("p1", dice_roll=1)  # p1 buys Rue A
    game.play_turn("p2", dice_roll=2)
    money_before = game.players[0].money

    game.play_turn("p1", dice_roll=4)  # full lap: back on Rue A

    assert game.players[0].money == money_before + SALARY


# --- Salary -------------------------------------------------------------------


def test_passing_start_pays_salary():
    game = make_started_game()
    game.players[0].position = 3

    game.play_turn("p1", dice_roll=3)  # 3 -> 0 -> 1 -> 2

    assert game.players[0].position == 2
    assert game.players[0].money == STARTING_MONEY + SALARY


def test_landing_on_start_pays_salary():
    game = make_started_game()
    game.players[0].position = 3

    game.play_turn("p1", dice_roll=1)

    assert game.players[0].position == 0
    assert game.players[0].money == STARTING_MONEY + SALARY


# --- Bankruptcy and winner -------------------------------------------------------


def test_player_who_cannot_pay_rent_goes_bankrupt_and_last_player_wins():
    game = make_started_game()
    game.play_turn("p1", dice_roll=1)  # p1 buys Rue A
    game.players[1].money = 30  # less than the rent of 50

    game.play_turn("p2", dice_roll=1)

    assert game.players[1].is_bankrupt
    assert game.players[1].money == 0
    assert game.players[0].money == STARTING_MONEY - 100 + 30
    assert game.status == GameStatus.FINISHED
    assert game.winner_id == "p1"


def test_bankrupt_player_loses_properties_and_is_skipped():
    game = make_started_game(player_count=3)
    game.play_turn("p1", dice_roll=1)  # p1 buys Rue A
    game.play_turn("p2", dice_roll=2)  # p2 lands on an empty square
    game.owners[3] = "p3"  # p3 owns Rue B
    game.players[2].money = 10  # less than the rent of 50

    game.play_turn("p3", dice_roll=1)  # p3 lands on Rue A and goes bankrupt

    assert game.players[2].is_bankrupt
    assert 3 not in game.owners  # Rue B is free again
    assert game.status == GameStatus.PLAYING  # two players are left

    game.play_turn("p1", dice_roll=1)
    game.play_turn("p2", dice_roll=1)

    assert game.current_player.id == "p1"  # p3 is skipped
