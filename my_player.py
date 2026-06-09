from player_hex import PlayerHex
from seahorse.game.action import Action
from game_state_hex import GameStateHex
from heapq import heappop, heappush
from math import inf

class MyPlayer(PlayerHex):
    """
    Player class for Hex game

    Attributes:
        piece_type (str): piece type of the player "R" for the first player and "B" for the second player
    """

    def __init__(self, piece_type: str, name: str = "MyPlayer"):
        """
        Initialize the PlayerHex instance.

        Args:
            piece_type (str): Type of the player's game piece
            name (str, optional): Name of the player (default is "bob")
        """
        super().__init__(piece_type, name)

    def compute_action(self, current_state: GameStateHex, remaining_time: float = 15*60, **kwargs) -> Action:
        """
        Use alpha-beta search with Hex-specific heuristics.

        Args:
            current_state (GameState): The current game state.

        Returns:
            Action: The best legal action found.
        """

        def shortest_path(board, piece_type: str):
            size = board.get_dimensions()[0]
            opponent = "B" if piece_type == "R" else "R"

            def cell_cost(cell_type: str) -> int | None:
                if cell_type == opponent or cell_type == "OUTSIDE":
                    return None
                return 0 if cell_type == piece_type else 1

            queue = []
            distances = {}
            predecessors = {}

            if piece_type == "R":
                for col in range(size):
                    cell_type = board.get_env().get((0, col), None)
                    if cell_type is None:
                        cost = 1
                    else:
                        cost = cell_cost(cell_type.get_type())
                    if cost is not None:
                        distances[(0, col)] = cost
                        predecessors[(0, col)] = None
                        heappush(queue, (cost, (0, col)))
            else:
                for row in range(size):
                    cell_type = board.get_env().get((row, 0), None)
                    if cell_type is None:
                        cost = 1
                    else:
                        cost = cell_cost(cell_type.get_type())
                    if cost is not None:
                        distances[(row, 0)] = cost
                        predecessors[(row, 0)] = None
                        heappush(queue, (cost, (row, 0)))

            while queue:
                cost, (row, col) = heappop(queue)
                if cost != distances.get((row, col)):
                    continue

                if (piece_type == "R" and row == size - 1) or (piece_type == "B" and col == size - 1):
                    path = []
                    current = (row, col)
                    while current is not None:
                        path.append(current)
                        current = predecessors.get(current)
                    path.reverse()
                    return cost, path

                for neighbor_type, (next_row, next_col) in board.get_neighbours(row, col).values():
                    next_cost = cell_cost(neighbor_type)
                    if next_cost is None:
                        continue
                    new_total = cost + next_cost
                    if new_total < distances.get((next_row, next_col), 10**9):
                        distances[(next_row, next_col)] = new_total
                        predecessors[(next_row, next_col)] = (row, col)
                        heappush(queue, (new_total, (next_row, next_col)))

            return 10**9, []

        def bridge_score(board, piece_type: str) -> int:
            score = 0
            env = board.get_env()
            for (row, col), piece in env.items():
                if piece.get_type() != piece_type:
                    continue
                for neighbor_type, (mid_row, mid_col) in board.get_neighbours(row, col).values():
                    if neighbor_type != "EMPTY":
                        continue
                    for other_type, (end_row, end_col) in board.get_neighbours(mid_row, mid_col).values():
                        if (end_row, end_col) == (row, col):
                            continue
                        if other_type == piece_type:
                            score += 1
            return score

        def local_features(board, piece_type: str, move=None) -> int:
            score = bridge_score(board, piece_type)
            own_cost, own_path = shortest_path(board, piece_type)
            opp_piece = "B" if piece_type == "R" else "R"
            opp_cost, opp_path = shortest_path(board, opp_piece)

            score += 300 * (opp_cost - own_cost)

            if own_cost == 0:
                score += 100000
            if opp_cost == 0:
                score -= 100000

            if move is not None:
                row, col = move
                size = board.get_dimensions()[0]
                center = (size - 1) / 2
                score -= int(abs(row - center) + abs(col - center))

                if move in own_path:
                    score += 60
                if move in opp_path:
                    score += 55

                own_neighbors = 0
                opp_neighbors = 0
                empty_neighbors = 0
                for neighbor_type, _ in board.get_neighbours(row, col).values():
                    if neighbor_type == piece_type:
                        own_neighbors += 1
                    elif neighbor_type == "EMPTY":
                        empty_neighbors += 1
                    elif neighbor_type != "OUTSIDE":
                        opp_neighbors += 1

                score += 10 * own_neighbors
                score -= 8 * opp_neighbors
                score += 2 * empty_neighbors

            return score

        def find_last_move(before: dict, after: dict):
            for position, piece in after.items():
                if position not in before and piece is not None:
                    return position
            return None

        def action_position(state: GameStateHex, action) -> tuple[int, int] | None:
            try:
                return state.convert_stateful_action_to_stateless_action(action).data["position"]
            except Exception:
                next_state = action.get_next_game_state()
                move = find_last_move(state.get_rep().get_env(), next_state.get_rep().get_env())
                return move

        def ordered_actions(state: GameStateHex, maximizing_piece: str, limit: int | None = None):
            board = state.get_rep()
            size = board.get_dimensions()[0]
            center = (size - 1) / 2
            stone_count = len(board.get_env())

            own_cost, own_path = shortest_path(board, maximizing_piece)
            opp_piece = "B" if maximizing_piece == "R" else "R"
            opp_cost, opp_path = shortest_path(board, opp_piece)

            important_positions = set()
            for path in (own_path, opp_path):
                for row, col in path:
                    important_positions.add((row, col))
                    for _, (next_row, next_col) in board.get_neighbours(row, col).values():
                        important_positions.add((next_row, next_col))

            actions = []
            for action in state.get_possible_stateful_actions():
                move = action_position(state, action)
                if move is None:
                    continue

                if stone_count <= 8:
                    allowed = True
                elif stone_count <= 24:
                    allowed = (
                        move in important_positions
                        or abs(move[0] - center) + abs(move[1] - center) <= size / 2
                    )
                else:
                    allowed = move in important_positions or abs(move[0] - center) + abs(move[1] - center) <= size / 3

                if not allowed:
                    continue

                next_state = action.get_next_game_state()
                score = local_features(next_state.get_rep(), maximizing_piece, move)

                if move in own_path:
                    score += 15
                if move in opp_path:
                    score += 20
                if own_cost <= 2:
                    score += 10
                if opp_cost <= 2:
                    score += 12

                actions.append((score, action, next_state, move))

            if not actions:
                for action in state.get_possible_stateful_actions():
                    move = action_position(state, action)
                    if move is None:
                        continue
                    next_state = action.get_next_game_state()
                    score = local_features(next_state.get_rep(), maximizing_piece, move)
                    actions.append((score, action, next_state, move))

            actions.sort(key=lambda item: item[0], reverse=True)

            if limit is None:
                return actions
            return actions[:limit]

        def win_now(state: GameStateHex, piece_type: str):
            target_id = None
            for player in state.players:
                if player.get_piece_type() == piece_type:
                    target_id = player.get_id()
                    break

            if target_id is None:
                return None

            for action in state.get_possible_stateful_actions():
                next_state = action.get_next_game_state()
                if next_state.is_done() and next_state.get_scores().get(target_id, 0) == 1:
                    return action
            return None

        def search(state: GameStateHex, depth: int, maximizing_piece: str, alpha: int, beta: int) -> int:
            if depth == 0 or state.is_done():
                return local_features(state.get_rep(), maximizing_piece)

            current_piece = state.get_active_player().get_piece_type()
            maximizing_turn = current_piece == maximizing_piece

            candidate_limit = 10 if depth >= 3 else 7
            actions = ordered_actions(state, maximizing_piece, candidate_limit)

            if maximizing_turn:
                value = -10**9
                for _, action, next_state, _ in actions:
                    value = max(value, search(next_state, depth - 1, maximizing_piece, alpha, beta))
                    alpha = max(alpha, value)
                    if alpha >= beta:
                        break
                return value

            value = 10**9
            for _, action, next_state, _ in actions:
                value = min(value, search(next_state, depth - 1, maximizing_piece, alpha, beta))
                beta = min(beta, value)
                if alpha >= beta:
                    break
            return value

        own_piece = self.get_piece_type()
        opponent_piece = "B" if own_piece == "R" else "R"

        for action in current_state.get_possible_stateful_actions():
            next_state = action.get_next_game_state()
            if next_state.is_done() and next_state.get_scores().get(current_state.get_active_player().get_id(), 0) == 1:
                return action

        immediate_block = None
        for action in current_state.get_possible_stateful_actions():
            next_state = action.get_next_game_state()
            if win_now(next_state, opponent_piece) is None:
                immediate_block = action
                break

        depth = 2
        stones = len(current_state.get_rep().get_env())
        if stones >= 20:
            depth = 3
        if stones >= 45:
            depth = 4

        best_action = None
        best_score = -10**9
        alpha = -10**9
        beta = 10**9

        for score, action, next_state, _move in ordered_actions(current_state, own_piece, 8):
            if win_now(next_state, opponent_piece) is not None:
                score -= 100000

            reply_value = search(next_state, depth - 1, own_piece, alpha, beta)
            total_score = max(score, reply_value)

            if total_score > best_score:
                best_score = total_score
                best_action = action

            alpha = max(alpha, best_score)

        if best_action is not None:
            return best_action if immediate_block is None else best_action
        if immediate_block is not None:
            return immediate_block
        raise ValueError("No legal action available.")
