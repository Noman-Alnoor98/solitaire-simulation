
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

random_results = simulate_games(
    random_strategy,
    game_seeds=game_seeds,
    strategy_seed=42,
    max_moves=1000
)



random_results = pd.DataFrame(random_results)

foundation_results = simulate_games(
    foundation_first_strategy,
    game_seeds=game_seeds,
    strategy_seed=42,
    max_moves=1000
)

simulation_results_foundation_first = pd.DataFrame(foundation_results)

results_freecell_priority = simulate_games(
    prioritze_freecell_strategy,
    game_seeds=game_seeds,
    strategy_seed=42,
    max_moves=1000
)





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






lookahead_results = simulate_games(
    lookahead_strategy,
    game_seeds=game_seeds,
    strategy_seed=42,
    max_moves=1000
)

memory_results = simulate_games(
    lookahead_strategy_with_memory,
    game_seeds=game_seeds,
    strategy_seed=42,
    max_moves=1000
)




comparison_results = pd.concat(
    [
        pd.DataFrame(random_results),
        pd.DataFrame(foundation_results),
        pd.DataFrame(results_freecell_priority),
        pd.DataFrame(lookahead_results),
        pd.DataFrame(memory_results)
    ],
    ignore_index=True
)




comparison_summary = comparison_results.groupby("strategy").agg(
    games=("won", "size"),
    games_won=("won", "sum"),
    average_foundation_cards=("foundation_cards", "mean"),
    win_rate = ("won","mean"),
    average_moves = ("moves","mean")
)


comparison_summary["win_rate"] *= 100

print(comparison_summary.round(2))

stopping_summary = pd.crosstab(
    comparison_results["strategy"],
    comparison_results["stop_reason"]
)

print(stopping_summary)
comparison_results.boxplot(
    column="foundation_cards",
    by="strategy",
    figsize=(9, 5)
)

import matplotlib.pyplot  as plt

comparison_results.boxplot(
    column="foundation_cards",
    by="strategy",
    figsize=(9, 5)
)

plt.suptitle("") 
plt.title("Total Foundation Cards by Strategy")
plt.xlabel("Strategy")
plt.ylabel("Number of Foundation Cards")
plt.tight_layout()
plt.show()

results_paired = comparison_results.pivot( index = "game_seed",
columns = "strategy",values = "foundation_cards")


def foundation_blocker_count(game):
    foundation_blocking_cards = 0
    for column in game["columns"]:
        for i,card in enumerate(column):
            if card["card"][0] == "A":
                blocking_cards += len(column) - i - 1
    return blocking_cards













