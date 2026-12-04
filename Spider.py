import random
import copy

#Card Formation
SUITS = ['♠', '♥', '♦', '♣']
RANKS = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K']

#Setup Functions
def choose_suits():
    while True:
        choice = input("How many suits? (1, 2, or 4): ")
        if choice in ['1', '2', '4']:
            return int(choice)
        else:
            print("Please type 1, 2, or 4.")

#Creates the base deck of 104 total cards
def create_deck(num_suits, seed=None):
    chosen_suits = SUITS[:num_suits]
    #Creates all the cards for the game
    deck = [(rank, suit) for suit in chosen_suits for rank in RANKS]
    deck *= (8 // num_suits)
    #Randomizes cards
    rng = random.Random(seed)
    rng.shuffle(deck)
    #Splits the deck between the tableau and the stock
    return deck[:54], deck[54:]

#Deals cards to the tableau
def deal_tableau(tableau):
    #Create base table for columns of cards
    columns = []
    i = 0
    #Deal cards to each column from the non-stock deck
    for col in range(10):
        #First 4 columns are 6 cards, rest are 5 cards
        if col < 4:
            count = 6
        else:
            count = 5
        #Deal cards to column face down
        cards = []
        for c in tableau[i:i + count]:
            cards.append({'card': c, 'face_up': False})
        #Last card of column made face up
        cards[len(cards) - 1]['face_up'] = True
        columns.append(cards)
        i += count   
    return columns

#Deals a card from the stock to each column
def deal_stock(columns, stock):
    #Doesn't deal if empty column
    for col in columns:
        if len(col) == 0:
            return False
    #Doesn't deal if stock empty
    if len(stock) == 0:
        return False
    for col in columns:
        card = stock.pop()
        col.append({'card': card, 'face_up': True})
    return True

def rank_value(card):
    return RANKS.index(card[0])

#Prints out the table configuration
def show(columns):
    for i in range(len(columns)):
        col = columns[i]
        cards = []
        for c in col:
            if c['face_up']:
                #Face up cards
                rank = c['card'][0]
                suit = c['card'][1]
                cards.append(rank + suit)
            else:
                #Face down cards
                cards.append('##')
        #Print card columns
        print(i, ' '.join(cards))

#Checks if the run is valid
def is_valid_run(cards):
    if len(cards) == 0 or not cards[0]['face_up']:
        return False
    #Compares each set of adjacent cards
    for i in range(len(cards) - 1):
        a = cards[i]
        b = cards[i + 1]
        if b['face_up'] == False:
            return False
        #Checks that suits are the same
        if a['card'][1] != b['card'][1]:                       
            return False
        #Checks that the next card has a rank one less than the current
        if rank_value(a['card']) != rank_value(b['card']) + 1:
            return False
    #Run is valid
    return True

#Determines all legal moves for the tableau
def legal_moves(columns):
    moves = []
    for src in range(10):
        for start in range(len(columns[src])):
            run = columns[src][start:]
            #Skip invalid run moves 
            if not is_valid_run(run):
                continue
            for dst in range(10):
                if dst == src:
                    continue
                target = columns[dst]
                if (len(target) == 0) or (rank_value(target[-1]['card']) == (rank_value(run[0]['card']) + 1)):
                    moves.append((src, start, dst))
    return moves

#Removes completed runs from the table
def remove_complete_runs(columns):
    removed = 0
    for col in columns:
        if len(col) >= 13:
            run = col[-13:]
            #Remove completed run
            if run[0]['card'][0] == 'K' and is_valid_run(run):
                del col[-13:]
                removed += 1
                #Flip newly exposed card
                if len(col) > 0:
                    col[-1]['face_up'] = True
    return removed

#Moves valid runs across columns
def move(columns, src, start, dst):
    #Cannot move to same column
    if src == dst:
        return False
    #Column out of bounds
    if (src < 0 or src > 9) or (dst < 0 or dst > 9):
        return False
    #Start out of viable bounds
    if start < 0 or start >= len(columns[src]):
        return False
    #Selected run
    run = columns[src][start:]
    #Checks run is valid
    if not is_valid_run(run):
        return False
    target = columns[dst]
    #If last card of target column is not 1 greater than first card of moving run and target run is not empty
    if (len(target) > 0) and (rank_value(target[-1]['card']) != (rank_value(run[0]['card']) + 1)):
        return False
    #Remove run from source column
    del columns[src][start:]
    #Append run to dest column
    for c in run:
        target.append(c)
    #Flip last card in column if cards still present
    if len(columns[src]) > 0:
        columns[src][-1]['face_up'] = True   
    return True

#Checks the game status and determines when end conditon has been met
def game_status(columns, stock, completed, stalled=0, stall_limit=200):
    #8 complete decks = win
    if completed == 8:
        return "win"
    can_deal = len(stock) > 0 and (all(len(col) > 0 for col in columns))
    if not can_deal and len(legal_moves(columns)) == 0:
        return "stuck"
    #Hit stall limit, infinite loop so end
    if stalled >= stall_limit:
        return "loop"
    return "playing"

#The loop for actively playing the game.
def play(num_suits):
    tableau, stock = create_deck(num_suits)
    columns = deal_tableau(tableau)
    completed = 0
    while True:
        status = game_status(columns, stock, completed)
        if status == "win":
            show(columns)
            print("You win!")
            break
        if status == "stuck":
            show(columns)
            print("No moves left...")
            break
        print()
        show(columns)
        print(f"stock: {len(stock)} cards")
        cmd = input("'src(column) start(column index) dst(column)', 'd' to deal, 'q' to quit: ").split()
        #Quit
        if cmd == ['q']:
            break
        #Deal
        if cmd == ['d']:
            if deal_stock(columns, stock):
                completed += remove_complete_runs(columns)
            else:
                print("Stock or column empty, can't deal!")
            continue
        try:
            src, start, dst = map(int, cmd)
            if move(columns, src, start, dst) == False:
                print("Invalid move...")
            else:
                completed += remove_complete_runs(columns)
        except (ValueError, IndexError):
            print("Type three numbers, source column, column index (zero-based), destination column.")

#Strategy Functions
#Chooses random move of legal moves available
def random_strategy(moves, columns):
    if len(moves) == 0:
        return None
    return random.choice(moves)

#Scored heuristic strategy with lookahead bonus
def scored_strategy(moves, columns):
    best = None
    best_score = 0
    for src, start, dst in moves:
        score = 0
        #Reveals a face-down card
        if start > 0 and not columns[src][start - 1]['face_up']:
            score += 10
        #Empties a column 
        if start == 0 and len(columns[dst]) > 0:
            score += 3
        #Lands on a same-suit card
        target = columns[dst]
        if len(target) > 0:
            if target[-1]['card'][1] == columns[src][start]['card'][1]:
                score += 5
            else:
                score -= 6
        #Don't break up an existing same-suit run
        if start > 0:
            above = columns[src][start - 1]
            #Checks run, same suit, and if card above is revealed
            if above['face_up'] and (above['card'][1] == columns[src][start]['card'][1]) and (rank_value(above['card']) == rank_value(columns[src][start]['card']) + 1):
                score -= 8
        #Moving onto an empty column with a non-King-start
        if len(target) == 0 and start == 0:
            score -= 10
        if score > 0:
            score += (lookahead_bonus(columns, (src, start, dst)) * 0.5)
        if score > best_score:
            best_score = score
            best = (src, start, dst)
    if best is None and any(len(c) == 0 for c in columns):
        best = fill_empty(moves, columns)
    return best

#Fills empty columns when a deal is the optimal move, but blocked
def fill_empty(moves, columns):
    options = []
    for m in moves:
        src, start, dst = m
        #Skips moves to non-empty destinations or full column moves
        if len(columns[dst]) != 0 or start == 0:
            continue
        #Skips moves that break runs
        above = columns[src][start - 1]
        first = columns[src][start]
        if above['face_up'] and (above['card'][1] == first['card'][1]) and (rank_value(above['card']) == rank_value(first['card']) + 1):
            continue
        options.append(m)
    #End game as stuck for no available options
    if len(options) == 0:
        return None
    def rank(m):
        src, start, dst = m
        reveals = not columns[src][start - 1]['face_up']
        return (not reveals, len(columns[src]) - start)
    return min(options, key=rank)

#Determines legal moves for the lookahead bonus calculation
def lookahead_bonus(columns, move_tuple):
    trial = copy.deepcopy(columns)
    src, start, dst = move_tuple
    move(trial, src, start, dst)
    return len(legal_moves(trial))

#Single Simulated Iteration
def run_game(num_suits, seed, strategy):
    #Initialize
    tableau, stock = create_deck(num_suits, seed)
    columns = deal_tableau(tableau)
    completed = 0
    stalled = 0
    history = []
    #Game loop
    while True:
        status = game_status(columns, stock, completed, stalled)
        #Game complete status
        if status != "playing":
            return status, completed, len(stock)
        #Strategy chosen move
        choice = strategy(legal_moves(columns), columns)
        #No choices, deal stock
        if choice is None:
            if deal_stock(columns, stock):
                completed += remove_complete_runs(columns)
                stalled = 0
                continue
            #Stock can't be dealt
            return "stuck", completed, len(stock)
        src, start, dst = choice
        history.append(choice)
        reveals = start > 0 and not columns[src][start - 1]['face_up']
        move(columns, src, start, dst)
        gained = remove_complete_runs(columns)
        completed += gained
        #Stall counter
        if reveals or gained > 0:
            stalled = 0
        else:
            stalled += 1

#Full Simulation
def run_many(num_suits, games, strategy):
    wins = 0
    total_runs = 0
    total_stock = 0
    results = {"win": 0, "stuck": 0, "loop": 0}
    #Runs iterations of the game using set strategy
    for seed in range(games):
        status, completed, stock = run_game(num_suits, seed, strategy)
        total_stock += stock
        results[status] += 1
        if status == "win":
            wins += 1
        total_runs += completed
    #Prints final stats of the sim
    print(f"{num_suits} suit game with {strategy.__name__}: {wins}/{games} wins, average completed runs: {total_runs / games:.2f},\nstock left: {total_stock / games:.2f}", results)

#Driver Function
if __name__ == "__main__":
    choice = ""
    while choice != "1" and choice != "2":
        choice = input("Play(1) or Sim(2)? ")
        if choice != "1" and choice != "2":
            print("Try again... Only 1 or 2 accepted.")
    
    if choice == "1":
        play(choose_suits())
        input("Press Enter to exit...")
    else:
        run_many(1, 1000, random_strategy)
        run_many(1, 1000, scored_strategy)
        run_many(2, 1000, random_strategy)
        run_many(2, 1000, scored_strategy)
        run_many(4, 1000, random_strategy)
        run_many(4, 1000, scored_strategy)
        input("Press Enter to exit...")
    