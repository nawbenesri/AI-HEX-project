from board_hex import BoardHex
from game_state_hex import GameStateHex
from my_player import MyPlayer


def main() -> None:
    red = MyPlayer("R", name="red")
    blue = MyPlayer("B", name="blue")
    players = [red, blue]
    board = BoardHex(env={}, dim=[11, 11])
    state = GameStateHex(
        scores={red.get_id(): 0, blue.get_id(): 0},
        active_player=red,
        players=players,
        rep=board,
        step=0,
    )

    action = red.compute_action(state)
    next_state = action.get_next_game_state()

    assert next_state.get_step() == 1
    assert len(next_state.get_rep().get_env()) == 1
    assert next_state.get_active_player().get_id() == blue.get_id()

    print("smoke test ok")


if __name__ == "__main__":
    main()