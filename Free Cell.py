


import random
from copy import deepcopy
import pandas as pd

suits = ["♠", "♥", "♦", "♣"]
ranks = ["A","2","3","4","5","6","7","8","9","10","J","Q","K"]
def create_deck():
    deck = []

    for i in suits:
        for j in ranks:
            deck.append((j,i))
    return deck

deck = create_deck()


def shuffle_deck(deck , seed = None):
    deck_copy = deck.copy()
    rng = random.Random(seed)
    rng.shuffle(deck_copy)
    return deck_copy

def deal_freecell(deck):
    deck_copy = deck.copy()
    tableau = [[],[],[],[],[],[],[],[]]
    for i in range(len(deck_copy)):
        card = deck_copy.pop()
        tableau[i%8].append({"card":card,"face_up": True})
    return tableau



def new_game(seed = None):
    deck = create_deck()
    shuffled = shuffle_deck(deck,seed = seed)
    columns = deal_freecell(shuffled)
    free_cells = [None]*4
    
    foundations = {s:[] for s in suits}

    return {
        "columns": columns,
        "free_cells": free_cells,
        "foundations": foundations,
    }


def move_to_freecell(game,column_index,cell_index):
    columns = game["columns"]
    free_cells = game["free_cells"]
    if not (0<=column_index<len(columns)):
        print("Index is Invalid")
        return False
    if len(columns[column_index]) == 0:
        print("Column is Empty")
        return False
    if not (0 <= cell_index < len(free_cells)):
        print("free cell index is invalid")
        return False
    if free_cells[cell_index] is not None :
        print("Free Cell is not Empty")
        return False

    card = columns[column_index].pop()
    free_cells[cell_index] = card
    return True

def rank_value(card):
    return ranks.index(card[0]) +1


colors = {
    "♠":"Black",
     "♥":"Red",
    "♦":"Red",
     "♣":"Black"
}

def can_be_placed(card,column):
    if len(column) == 0 :
        return True
    else:
        moving = card["card"]
        target = column[-1]["card"]
        if rank_value(target) != (rank_value(moving)+1):
            return False
        if colors[moving[1]] == colors[target[1]]:
            return False
        
    return True

def move_across_cols(game,source_index,destination_index):
    columns = game["columns"]
    if not (0<=source_index<len(columns) and (0<=destination_index<len(columns))):
        print("Index is Invalid")
        return False
    if source_index == destination_index:
        return False
    if len(columns[source_index]) == 0:
        return False
    card = columns[source_index][-1]
    if not can_be_placed(card,columns[destination_index]):
        return False
    moving_card = columns[source_index].pop()
    columns[destination_index].append(moving_card)
    return True


def move_from_freecell(game,cell_index,column_index):
    columns = game["columns"]
    free_cells = game["free_cells"]
    if not (0<=column_index<len(columns)):
        print("Index is Invalid")
        return False
    if not (0 <= cell_index < len(free_cells)):
        print("free cell index is invalid")
        return False
    if free_cells[cell_index] is  None:
        print("Free Cell is Empty")
        return False

    card = free_cells[cell_index]
    if not can_be_placed(card,columns[column_index]):
        return False
    columns[column_index].append(card)
    free_cells[cell_index] = None
    return  True


def foundation_move_check(card,foundation):
    moving = card["card"]
    foundation_empty = True
    if len(foundation) != 0:
        foundation_empty = False
    if foundation_empty:
        if moving[0] == "A":
            return True
    else:
        target = foundation[-1]["card"]
        if moving[1] == target[1] and rank_value(moving) == rank_value(target) + 1:
            return True
    return False


def move_column_to_foundation(game,column_index):
    columns = game["columns"]
    foundations = game["foundations"]

    if not (0 <= column_index < len(columns)):
        return False

    if len(columns[column_index]) == 0:
        return False
    
    card = columns[column_index][-1]
    suit = card["card"][1]
    foundation = foundations[suit]
    if  foundation_move_check(card,foundation):
         moving_card = columns[column_index].pop()
         foundation.append(moving_card)
         return True
    return False



def move_freecell_to_foundation(game,freecell_index):
    freecells = game["free_cells"]
    foundations = game["foundations"]

    if not (0 <= freecell_index < len(freecells)):
        return False

    if freecells[freecell_index] is None:
        return False

    card = freecells[freecell_index]
    suit = card["card"][1]
    foundation = foundations[suit]
    if  foundation_move_check(card,foundation):
         freecells[freecell_index] = None
         foundation.append(card)
         return True
    return False


def game_won(game):
    foundations = game["foundations"]
    while True:
        for foundation in foundations.values():
            if len(foundation) != 13:
                return False
        break
    return True


def legal_move(game):
    columns = game["columns"]
    free_cells = game["free_cells"]
    foundations = game["foundations"]
    moves = []
    for i in range(len(columns)):
        if len(columns[i]) == 0:
            continue
        source_card = columns[i][-1]
        suit = source_card["card"][1]
        foundation = foundations[suit]

        if foundation_move_check(source_card, foundation):
            moves.append({
                            "type": "column_to_foundation",
                            "source": i,
                            "destination": suit
            })
        for j in range(len(columns)):
            if i == j:
                continue
            if can_be_placed(source_card,columns[j]):
                moves.append(
                    {"type" : "column_to_column",
                    "source": i,
                    "destination":j
                    }
                )
        for j in range(len(free_cells)):
            if free_cells[j] is None:
                moves.append({
                    "type": "column_to_freecell",
                    "source": i,
                    "destination":j
                })
    for i in range(len(free_cells)):
            if free_cells[i] is None:
                continue
            card = free_cells[i]
            suit = card["card"][1]
            foundation = foundations[suit]

            if foundation_move_check(card, foundation):
                moves.append({
                            "type": "freecell_to_foundation",
                            "source": i,
                            "destination": suit
                                })
            for j in range(len(columns)):
                if can_be_placed(card,columns[j]):
                    moves.append({
                        "type":"freecell_to_column",
                        "source":i,
                        "destination":j
                    })

    return moves

def apply_move(game,move):
    move_type = move["type"]
    source = move["source"]
    destination = move["destination"]

    if move_type == "column_to_column":
        return move_across_cols(game,source,destination)
    if move_type == "column_to_freecell":
        return move_to_freecell(game,source,destination)
    if move_type == "freecell_to_column":
        return move_from_freecell(game,source,destination)
    if move_type == "column_to_foundation":
        return move_column_to_foundation(game,source)
    if move_type == "freecell_to_foundation":
        return move_freecell_to_foundation(game,source)
    return False
    
    
def check_moves(game):
    before = deepcopy(game)
    moves = legal_move(game)
    assert game == before, "Moves changed the board"
    for move in moves:
        trial_game = deepcopy(before)
        assert apply_move(trial_game,move) is True,(
            f"Cannot apply move : {move}"
        )
    print(f"Passed: {len(moves)} moves are working")

def random_strategy(game,moves,rng):
    assert len(moves) != 0, "No legal moves"
    return rng.choice(moves)

def simulate(strategy, game_seed,strategy_seed,max_moves = 100000):
    game = new_game(seed = game_seed)
    rng = random.Random(strategy_seed)
    moves_played = 0
    stop_reason = None
    while True:
        if not game_won(game):
            if not moves_played >= max_moves:
                moves = legal_move(game)
                if len(moves) == 0:
                    stop_reason = "no_moves_left"
                    break
                chosen_move = strategy(game,moves,rng)
                if not apply_move(game,chosen_move):
                    raise RuntimeError(f"Move was rejectd: {chosen_move}")
                moves_played += 1
            else:
                stop_reason = "move_limit_reached"
                break
        else:
            stop_reason = "game_won"
            break
    return {
        "won": stop_reason == "game_won",
        "moves": moves_played,
        "foundation_cards": sum(
            len(pile) for pile in game["foundations"].values()
                ),
        "stop_reason": stop_reason,
        "game_seed": game_seed,
        "strategy_seed": strategy_seed
    }

def simulate_games(strategy,game_seeds,strategy_seed = 1998, max_moves = 1000):
    results = []
    
    for run, seed in enumerate(game_seeds):
        result = simulate(strategy,game_seed=seed,strategy_seed=strategy_seed+run,max_moves=1000)
        result["strategy"]  = strategy.__name__
        result["max_moves"] = max_moves
        results.append(result)
        print(f"Completed {run + 1}/{len(game_seeds)}", flush=True)

        pd.DataFrame(results).to_csv(
            f"{strategy.__name__}_partial.csv",
            index=False
        )
    return results





def foundation_first_strategy(game,moves,rng):
    if len(moves) == 0:
        return None
    foundation_moves = [move for move in moves if move["type"] in ("column_to_foundation","freecell_to_foundation")]
    if len(foundation_moves) != 0:
        return rng.choice(foundation_moves)
    else:
        return rng.choice(moves)


def prioritze_freecell_strategy(game,moves,rng):
    if len(moves) == 0:
        return None
    foundation_moves = [move for move in moves if move["type"] in ("column_to_foundation","freecell_to_foundation")]
    if len(foundation_moves) != 0:
        return rng.choice(foundation_moves)
    freecell_to_column_moves = [move for move in moves if move["type"] == "freecell_to_column"]
    if len(freecell_to_column_moves) !=0:
        return rng.choice(freecell_to_column_moves)
    else:
        return rng.choice(moves)




game_seeds = range(10000, 11000)






def ace_blocker_count(game):
    blocking_cards = 0
    for column in game["columns"]:
        for i,card in enumerate(column):
            if card["card"][0] == "A":
                blocking_cards += len(column) - i - 1
    return blocking_cards



def score_game(game):
    foundation_cards = sum([len(pile) for pile in game["foundations"].values()])
    empty_freecells = sum(cell is None for cell in game["free_cells"])
    empty_columns = sum(len(column) == 0 for column in game["columns"])
    return (10*foundation_cards + 2*empty_freecells + 5*empty_columns -3*ace_blocker_count(game))


def lookahead_strategy(game,moves,rng):
    from copy import deepcopy
    best_score = -float("inf")
    if len(moves) == 0:
        return None
    best_moves = []
    for move in moves:

        test_game = deepcopy(game)
        if not apply_move(test_game,move):
            raise RuntimeError(f"Move was rejected: {move}")
        candidate = score_game(test_game)
        if candidate>best_score:
            best_score = candidate
            best_moves = [move]
        elif candidate == best_score:
            best_moves.append(move)
    return rng.choice(best_moves)



def game_state_key(game):
    column_key = tuple(
        tuple(card["card"] for card in column) for column in game["columns"]
    )
    freecell_key = tuple(None if cell is None else cell["card"] for  cell in game["free_cells"])
    foundation_keys = tuple(len(game["foundations"][suit]) for suit in suits)
    return column_key, freecell_key, foundation_keys


def lookahead_strategy_with_memory(game,moves,rng):
    from copy import deepcopy
    best_score = -float("inf")
    if len(moves) == 0:
        return None
    visits = game.setdefault("state_visits",{})
    current_key = game_state_key(game)
    visits[current_key] = visits.get(current_key,0) + 1
    best_moves = []
    for move in moves:
        test_game = deepcopy({name: game[name] for name in ("columns","free_cells","foundations")})
        if not apply_move(test_game,move):
            raise RuntimeError(f"Move was rejected: {move}")
        candidate = (score_game(test_game) - 5* visits.get(game_state_key(test_game),0))
        if candidate>best_score:
            best_score = candidate
            best_moves = [move]
        elif candidate == best_score:
            best_moves.append(move)
    return rng.choice(best_moves)






# lookahead_results = simulate_games(
#     lookahead_strategy,
#     game_seeds=game_seeds,
#     strategy_seed=42,
#     max_moves=1000
# )
# pd.DataFrame(lookahead_strategy).to_csv(
#     "lookahead_results.csv",
#     index=False
# )
# memory_results = simulate_games(
#     lookahead_strategy_with_memory,
#     game_seeds=game_seeds,
#     strategy_seed=42,
#     max_moves=1000
# )

# pd.DataFrame(memory_results).to_csv(
#     "memory_results.csv",
#     index=False
# )





def foundation_blocker_count(game):
    blocking_cards = 0
    for column in game["columns"]:
        for i,card in enumerate(column):
            suit = card["card"][1]
            foundation = game["foundations"][suit]
            needed_rank = len(foundation) + 1
            if rank_value(card["card"]) == needed_rank:
                blocking_cards +=  len(column) - i - 1
    return blocking_cards



def score_game2(game):
    foundation_cards = sum([len(pile) for pile in game["foundations"].values()])
    empty_freecells = sum(cell is None for cell in game["free_cells"])
    empty_columns = sum(len(column) == 0 for column in game["columns"])
    return (10*foundation_cards + 2*empty_freecells + 5*empty_columns -3*foundation_blocker_count(game))









def lookahead_strategy_with_memory2(game,moves,rng):
    from copy import deepcopy
    best_score = -float("inf")
    if len(moves) == 0:
        return None
    visits = game.setdefault("state_visits",{})
    current_key = game_state_key(game)
    visits[current_key] = visits.get(current_key,0) + 1
    best_moves = []
    for move in moves:
        test_game = deepcopy({name: game[name] for name in ("columns","free_cells","foundations")})
        if not apply_move(test_game,move):
            raise RuntimeError(f"Move was rejected: {move}")
        candidate = (score_game2(test_game) - 5* visits.get(game_state_key(test_game),0))
        if candidate>best_score:
            best_score = candidate
            best_moves = [move]
        elif candidate == best_score:
            best_moves.append(move)
    return rng.choice(best_moves)






def lookahead_strategy_with_memory3(game,moves,rng):
    from copy import deepcopy
    best_score = -float("inf")
    if len(moves) == 0:
        return None
    visits = game.setdefault("state_visits",{})
    current_key = game_state_key(game)
    visits[current_key] = visits.get(current_key,0) + 1
    best_moves = []
    for move in moves:
        test_game = deepcopy({name: game[name] for name in ("columns","free_cells","foundations")})
        if not apply_move(test_game,move):
            raise RuntimeError(f"Move was rejected: {move}")
        if game_won(test_game):
            candidate = float("inf")

        elif len(legal_move(test_game)) == 0:
            candidate = -float("inf")

        else:
            candidate = (
             score_game2(test_game)
             - 5 * visits.get(game_state_key(test_game), 0)
            )
        if candidate>best_score:
            best_score = candidate
            best_moves = [move]
        elif candidate == best_score:
            best_moves.append(move)
    return rng.choice(best_moves)




# random_results = simulate_games(
#     random_strategy,
#     game_seeds=game_seeds,
#     strategy_seed=42,
#     max_moves=1000
# )



# pd.DataFrame(random_results).to_csv(
#     "random_results.csv",
#     index=False
# )
# # foundation_results = simulate_games(
# #     foundation_first_strategy,
# #     game_seeds=game_seeds,
# #     strategy_seed=42,
# #     max_moves=1000
# # )

# # simulation_results_foundation_first = pd.DataFrame(foundation_results)

# # results_freecell_priority = simulate_games(
# #     prioritze_freecell_strategy,
# #     game_seeds=game_seeds,
# #     strategy_seed=42,
# #     max_moves=1000
# # )
# pd.DataFrame(results_freecell_priority).to_csv(
#     "results_freecell_priority.csv",
#     index=False
# )




# memory2_results = simulate_games(
#     lookahead_strategy_with_memory2,
#     game_seeds=game_seeds,
#     strategy_seed=42,
#     max_moves=1000
# )

# pd.DataFrame(memory2_results).to_csv(
#     "memory2_results.csv",
#     index=False
# )


# memory3_results = simulate_games(
#     lookahead_strategy_with_memory3,
#     game_seeds=game_seeds,
#     strategy_seed=42,
#     max_moves=1000)



# pd.DataFrame(memory3_results).to_csv(
#     "memory3_results.csv",
#     index=False
# )



def canonical_game_state_key(game):
    column_keys = tuple(sorted(tuple(card["card"] for card in column) for column in game["columns"]))
    freecell_keys = tuple(sorted(cell["card"] for cell in game["free_cells"] if cell is not None))
    foundation_keys = tuple(len(game["foundations"][suit]) for suit in suits)
    return column_keys, freecell_keys, foundation_keys






def lookahead_strategy_with_memory4(game,moves,rng):
    from copy import deepcopy
    best_score = -float("inf")
    if len(moves) == 0:
        return None
    visits = game.setdefault("state_visits",{})
    current_key = canonical_game_state_key(game)
    visits[current_key] = visits.get(current_key,0) + 1
    best_moves = []
    for move in moves:
        test_game = deepcopy({name: game[name] for name in ("columns","free_cells","foundations")})
        if not apply_move(test_game,move):
            raise RuntimeError(f"Move was rejected: {move}")
        if game_won(test_game):
            candidate = float("inf")

        elif len(legal_move(test_game)) == 0:
            candidate = -float("inf")

        else:
            candidate = (
             score_game2(test_game)
             - 5 * visits.get(canonical_game_state_key(test_game), 0)
            )
        if candidate>best_score:
            best_score = candidate
            best_moves = [move]
        elif candidate == best_score:
            best_moves.append(move)
    return rng.choice(best_moves)



# memory4_results = simulate_games(
#     lookahead_strategy_with_memory4,
#     game_seeds=game_seeds,
#     strategy_seed=42,
#     max_moves=1000
# )


# pd.DataFrame(memory_results).to_csv(
#     "memory4_results.csv",
#     index=False
# )


def next_best_score(game, visits):
    from copy import deepcopy
    if game_won(game):
        return float("inf")
    moves = legal_move(game)
    if len(moves) == 0:
        return  -float("inf")
    best_score = -float("inf")
    for move in moves:
        test_game = deepcopy({name:game[name] for name in ("columns","free_cells","foundations")})
        if not apply_move(test_game, move):
            raise RuntimeError(f"Move was rejected: {move}")
        if game_won(test_game):
            candidate = float("inf")
        elif len(legal_move(test_game)) == 0:
            candidate = -float("inf")
        else:
            candidate = (score_game2(test_game) - 5*visits.get(game_state_key(test_game),0))
        best_score = max(best_score,candidate)
    return best_score


def lookahead_strategy_with_memory5(game,moves,rng):
    from copy import deepcopy
    best_score = -float("inf")
    if len(moves) == 0:
        return None
    visits = game.setdefault("state_visits",{})
    current_key = game_state_key(game)
    visits[current_key] = visits.get(current_key,0) + 1
    best_moves = []
    for move in moves:
        test_game = deepcopy({name: game[name] for name in ("columns","free_cells","foundations")})
        if not apply_move(test_game,move):
            raise RuntimeError(f"Move was rejected: {move}")
        if game_won(test_game):
            return move

        candidate = (
            next_best_score(test_game, visits)
            - 5 * visits.get(game_state_key(test_game), 0)
            )
        if candidate>best_score:
            best_score = candidate
            best_moves = [move]
        elif candidate == best_score:
            best_moves.append(move)
    return rng.choice(best_moves)




# memory5_results = simulate_games(
#     lookahead_strategy_with_memory5,
#     game_seeds= game_seeds,
#     strategy_seed=42,
#     max_moves=1000
# )




# pd.DataFrame(memory5_results).to_csv(
#     "memory5_results.csv",
#     index=False
# )


score_weights = {"foundation":10,
                 "freecell":2,
                 "column":5,
                 "blocker":3,
                 "visit":5}

def weighted_score(game,weights):
    foundation_cards = sum([len(pile) for pile in game["foundations"].values()])
    empty_freecells = sum(cell is None for cell in game["free_cells"])
    empty_columns = sum(len(column) == 0 for column in game["columns"])
    return  (
    weights["foundation"] * foundation_cards
    + weights["freecell"] * empty_freecells
    + weights["column"] * empty_columns
    - weights["blocker"] * foundation_blocker_count(game)
            )

def next_best_score2(game, visits,weights = None):
    from copy import deepcopy
    if weights is None:
        weights = score_weights
    if game_won(game):
        return float("inf")
    moves = legal_move(game)
    if len(moves) == 0:
        return  -float("inf")
    best_score = -float("inf")
    for move in moves:
        test_game = deepcopy({name:game[name] for name in ("columns","free_cells","foundations")})
        if not apply_move(test_game, move):
            raise RuntimeError(f"Move was rejected: {move}")
        if game_won(test_game):
            candidate = float("inf")
        elif len(legal_move(test_game)) == 0:
            candidate = -float("inf")
        else:
            candidate = (
                weighted_score(test_game, weights)
                    - weights["visit"] * visits.get(game_state_key(test_game), 0)
                            )
        best_score = max(best_score,candidate)
    return best_score


def lookahead_strategy_with_memory5_optim(game,moves,rng,weights = None):
    from copy import deepcopy
    if weights is None:
        weights = score_weights
    best_score = -float("inf")
    if len(moves) == 0:
        return None
    visits = game.setdefault("state_visits",{})
    current_key = game_state_key(game)
    visits[current_key] = visits.get(current_key,0) + 1
    best_moves = []
    for move in moves:
        test_game = deepcopy({name: game[name] for name in ("columns","free_cells","foundations")})
        if not apply_move(test_game,move):
            raise RuntimeError(f"Move was rejected: {move}")
        if game_won(test_game):
            return move
        candidate = (
                    next_best_score2(test_game, visits, weights)
             - weights["visit"] * visits.get(game_state_key(test_game), 0)
            )
        if candidate>best_score:
            best_score = candidate
            best_moves = [move]
        elif candidate == best_score:
            best_moves.append(move)
    return rng.choice(best_moves)



from functools import partial

tuning_seeds = range(10000, 10100)

base_weights = score_weights.copy()
base_weights["blocker"] = 1

baseline = pd.read_csv("tuning_blocker_1.csv")

search_results = [{
    "freecell": 2,
    "games": len(baseline),
    "wins": int(baseline["won"].sum())
}]

for freecell in (1, 4):
    trial_weights = base_weights.copy()
    trial_weights["freecell"] = freecell


    trial_strategy = partial(
        lookahead_strategy_with_memory5_optim,
        weights=trial_weights
    )
    trial_strategy.__name__ = f"v5_b1_freecell_{freecell}"

    print(f"Testing freecell weight {freecell}", flush=True)

    results = simulate_games(
        trial_strategy,
        game_seeds=tuning_seeds,
        strategy_seed=42,
        max_moves=1000
    )

    frame = pd.DataFrame(results)

    for name, value in trial_weights.items():
        frame[f"weight_{name}"] = value

    frame.to_csv(f"tuning_freecell_b1_{freecell}.csv", index=False)

    wins = int(frame["won"].sum())
    search_results.append({
        "freecell": freecell,
        "games": len(frame),
        "wins": wins
    })

    leaderboard = pd.DataFrame(search_results)
    leaderboard = leaderboard.sort_values("wins", ascending=False)
    leaderboard.to_csv("freecell_weight_search_b1.csv", index=False)

    print(leaderboard, flush=True)


# comparison_results = pd.concat(
#     [
#         pd.DataFrame(memory5_results)
#     ],
#     ignore_index=True
# )




# comparison_summary = comparison_results.groupby("strategy").agg(
#     games=("won", "size"),
#     games_won=("won", "sum"),
#     average_foundation_cards=("foundation_cards", "mean"),
#     win_rate = ("won","mean"),
#     average_moves = ("moves","mean")
# )


# comparison_summary["win_rate"] *= 100

# print(comparison_summary.round(2))

# stopping_summary = pd.crosstab(
#     comparison_results["strategy"],
#     comparison_results["stop_reason"]
# )

# print(stopping_summary)




# comparison_results.boxplot(
#     column="foundation_cards",
#     by="strategy",
#     figsize=(9, 5)
# )

# import matplotlib.pyplot  as plt

# comparison_results.boxplot(
#     column="foundation_cards",
#     by="strategy",
#     figsize=(9, 5)
# )

# plt.suptitle("") 
# plt.title("Total Foundation Cards by Strategy")
# plt.xlabel("Strategy")
# plt.ylabel("Number of Foundation Cards")
# plt.tight_layout()
# plt.show()

