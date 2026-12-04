#!/usr/bin/env python3
"""Tournament harness for the Prisoners' Dilemma players.

Every player module in PLAYER_MODULES is matched against every other one (round
robin), and optionally profiled against a set of reference strategies.  The
actual game logic comes from game.py (class Game), so this script only decides
who plays whom and how the results are displayed.

Usage:
    python tournament.py                          # round robin, 20 rounds per match
    python tournament.py -n 100                   # 100 rounds per match
    python tournament.py --vs-fixed               # also profile vs reference strategies
    python tournament.py --no-iterations          # mimic game_launch.py (number_of_iterations=0)
    python tournament.py --pair player3 player7   # one verbose match, with game.py's log
    python tournament.py --help
"""

import argparse
import contextlib
import importlib
import io
import random
import sys

from game import Game

# Standard course payoff matrix: ((C,C), (C,D)), ((D,C), (D,D)) with
# entry [moveA][moveB] = (payoffA, payoffB).  False = COOPERATE, True = DEFECT.
PAYOFF_MATRIX = (((4, 4), (1, 6)), ((6, 1), (2, 2)))

# The random reference strategy is re-seeded with this value before every match,
# so a run is reproducible and two players with the same code always get the
# same result against it.  Override with --seed.
RANDOM_SEED = 0
_RNG = random.Random(RANDOM_SEED)

# The player implementations that take part in the tournament.
PLAYER_MODULES = [
    "player",
    "player_best",
    "player1",
    "player2",
    "player3",
    "player4",
    "player5",
    "player6",
    "player7",
    "player8",
    "player9",
    "player10",
]


# --------------------------------------------------------------------------
# Reference strategies, used only for the --vs-fixed profile.  They implement
# the same three-method interface as MyPlayer so that game.Game can drive them.
# --------------------------------------------------------------------------
class AlwaysCooperate:
    name = "AllC"

    def __init__(self, payoff_matrix, number_of_iterations=0):
        self.payoff_matrix = payoff_matrix
        self.number_of_iterations = number_of_iterations
        self.my_moves = []
        self.enemy_moves = []

    def record_last_moves(self, my, enemy):
        self.my_moves.append(my)
        self.enemy_moves.append(enemy)

    def move(self):
        return False


class AlwaysDefect:
    name = "AllD"

    def __init__(self, payoff_matrix, number_of_iterations=0):
        self.payoff_matrix = payoff_matrix
        self.number_of_iterations = number_of_iterations
        self.my_moves = []
        self.enemy_moves = []

    def record_last_moves(self, my, enemy):
        self.my_moves.append(my)
        self.enemy_moves.append(enemy)

    def move(self):
        return True


class TitForTat:
    name = "TFT"

    def __init__(self, payoff_matrix, number_of_iterations=0):
        self.payoff_matrix = payoff_matrix
        self.number_of_iterations = number_of_iterations
        self.my_moves = []
        self.enemy_moves = []

    def record_last_moves(self, my, enemy):
        self.my_moves.append(my)
        self.enemy_moves.append(enemy)

    def move(self):
        if not self.enemy_moves:
            return False
        return self.enemy_moves[-1]


class Alternator:
    name = "Alt"

    def __init__(self, payoff_matrix, number_of_iterations=0):
        self.payoff_matrix = payoff_matrix
        self.number_of_iterations = number_of_iterations
        self.my_moves = []
        self.enemy_moves = []

    def record_last_moves(self, my, enemy):
        self.my_moves.append(my)
        self.enemy_moves.append(enemy)

    def move(self):
        return len(self.my_moves) % 2 == 1


class RandomPlayer:
    name = "Rand"

    def __init__(self, payoff_matrix, number_of_iterations=0):
        self.payoff_matrix = payoff_matrix
        self.number_of_iterations = number_of_iterations
        self.my_moves = []
        self.enemy_moves = []

    def record_last_moves(self, my, enemy):
        self.my_moves.append(my)
        self.enemy_moves.append(enemy)

    def move(self):
        return _RNG.random() < 0.5


REFERENCE_STRATEGIES = [AlwaysCooperate, AlwaysDefect, TitForTat, Alternator, RandomPlayer]


# --------------------------------------------------------------------------
# Match playing
# --------------------------------------------------------------------------
def load_player(module_name):
    """Import <module_name>.py from the current directory and return its MyPlayer."""
    try:
        module = importlib.import_module(module_name)
    except ImportError as exc:
        sys.exit("cannot import %r: %s" % (module_name, exc))
    if not hasattr(module, "MyPlayer"):
        sys.exit("module %r does not define MyPlayer" % module_name)
    return module.MyPlayer


def play_match(player_class, opponent_class, iterations, pass_iterations,
               quiet=True):
    """Play one game and return (player payoff, opponent payoff).

    game.Game.run() prints a line for every iteration; with quiet=True (the
    default, used by the tables) that output goes to a sink, with quiet=False
    (the --pair mode) it is shown.
    """
    _RNG.seed(RANDOM_SEED)
    if pass_iterations:
        player = player_class(PAYOFF_MATRIX, iterations)
        opponent = opponent_class(PAYOFF_MATRIX, iterations)
    else:
        # game_launch.py constructs the players with the payoff matrix only, so
        # number_of_iterations stays at its default 0 and every "last round"
        # rule inside the players is disabled.
        player = player_class(PAYOFF_MATRIX)
        opponent = opponent_class(PAYOFF_MATRIX)

    game = Game(player, opponent, PAYOFF_MATRIX, iterations)
    if quiet:
        with contextlib.redirect_stdout(io.StringIO()):
            game.run()
    else:
        game.run()
    return tuple(game.get_players_payoffs())


def play_match_verbose(player_class, opponent_class, iterations, pass_iterations):
    """Like play_match(), but keeps game.py's per-iteration log."""
    return play_match(player_class, opponent_class, iterations, pass_iterations,
                      quiet=False)


# --------------------------------------------------------------------------
# Report helpers
# --------------------------------------------------------------------------
def column(label, width=12):
    return label.ljust(width)[:width]


def print_round_robin(names, classes, iterations, pass_iterations):
    total = dict.fromkeys(names, 0)
    grid = {name: {} for name in names}

    # The payoff matrix is symmetric (payoff[a][b] is payoff[b][a] transposed),
    # so one game per unordered pair is enough: swapping the seats would only
    # swap the two payoffs.
    for index, name_a in enumerate(names):
        for name_b in names[index + 1:]:
            payoff_a, payoff_b = play_match(
                classes[name_a], classes[name_b], iterations, pass_iterations
            )
            grid[name_a][name_b] = payoff_a
            grid[name_b][name_a] = payoff_b
            total[name_a] += payoff_a
            total[name_b] += payoff_b

    print()
    print("ROUND ROBIN - payoff of the row player against the column player")
    print("(%d rounds per match, %d matches per player)"
          % (iterations, len(names) - 1))
    print()
    header = column("") + column("total") + "".join(column(n) for n in names)
    print(header)
    print("-" * len(header))
    for name in names:
        cells = "".join(
            column("--" if other == name else str(grid[name][other]))
            for other in names
        )
        print(column(name) + column(str(total[name])) + cells)
    print("-" * len(header))

    ranking = sorted(names, key=lambda n: total[n], reverse=True)
    matches = len(names) - 1
    print()
    print("RANKING (total points, average per match)")
    for position, name in enumerate(ranking, start=1):
        print("  %2d. %-14s %5d  (%6.2f per match)"
              % (position, name, total[name], total[name] / matches))
    return total, grid


def print_fixed_profile(names, classes, iterations, pass_iterations):
    opponents = [strategy.name for strategy in REFERENCE_STRATEGIES]
    print()
    print("PROFILE AGAINST REFERENCE STRATEGIES - my payoff")
    print()
    header = column("") + "".join(column(o) for o in opponents) + column("mean")
    print(header)
    print("-" * len(header))
    profile = {}
    for name in names:
        scores = []
        for strategy in REFERENCE_STRATEGIES:
            payoff, _ = play_match(classes[name], strategy, iterations, pass_iterations)
            scores.append(payoff)
        profile[name] = scores
        cells = "".join(column(str(score)) for score in scores)
        print(column(name) + cells + column("%.1f" % (sum(scores) / len(scores))))
    print("-" * len(header))
    print("AllC = always cooperate, AllD = always defect, TFT = tit-for-tat,")
    print("Alt = cooperate/defect alternation, Rand = random move.")
    return profile


# --------------------------------------------------------------------------
# Entry point
# --------------------------------------------------------------------------
def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Round-robin tournament of the Prisoners' Dilemma players.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Players are loaded from %s." % ", ".join(PLAYER_MODULES),
    )
    parser.add_argument("-n", "--iterations", type=int, default=20,
                        help="rounds per match (default: 20)")
    parser.add_argument("--no-iterations", dest="pass_iterations",
                        action="store_false",
                        help="do not pass number_of_iterations to the players, "
                             "exactly like game_launch.py does")
    parser.add_argument("--vs-fixed", action="store_true",
                        help="also profile every player against the reference "
                             "strategies (AllC, AllD, TFT, Alternator, Random)")
    parser.add_argument("--pair", nargs=2, metavar=("MODULE_A", "MODULE_B"),
                        help="play a single match between two modules and show "
                             "game.py's per-iteration log")
    parser.add_argument("--seed", type=int, default=0,
                        help="seed of the random reference strategy; it is "
                             "re-applied before every match (default: 0)")
    args = parser.parse_args(argv)

    if args.iterations < 1:
        parser.error("--iterations must be at least 1")

    global RANDOM_SEED
    RANDOM_SEED = args.seed

    if args.pair:
        name_a, name_b = args.pair
        class_a, class_b = load_player(name_a), load_player(name_b)
        payoff_a, payoff_b = play_match_verbose(
            class_a, class_b, args.iterations, args.pass_iterations
        )
        print()
        print("%s got: %s" % (name_a, payoff_a))
        print("%s got: %s" % (name_b, payoff_b))
        return 0

    classes = {name: load_player(name) for name in PLAYER_MODULES}
    names = list(PLAYER_MODULES)

    print_round_robin(names, classes, args.iterations, args.pass_iterations)
    if args.vs_fixed:
        print_fixed_profile(names, classes, args.iterations, args.pass_iterations)

    if not args.pass_iterations:
        print()
        print("NOTE: --no-iterations was used, so number_of_iterations was 0 and")
        print("      every 'last round' rule inside the players stayed inactive.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
