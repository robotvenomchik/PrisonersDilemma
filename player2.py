# player2.py -- "First impression": one round of observation, then a permanent
# decision.
#
# move() returns False = COOPERATE and True = DEFECT.
#
# Behaviour:
#   1. Round 1: cooperate.
#   2. From round 2 on: cooperate for ever if the opponent's *first* move was a
#      cooperation, otherwise defect for ever.
#
# Implementation note: the apparent "remember that we already looked at the
# first move" step is written as `self.enemy_moves[0]==True` - a comparison
# whose result is discarded, not an assignment - so it does nothing. The result
# is the same anyway, because the decision is simply re-evaluated from the same
# stored first move in every round.
#
# Strengths: never starts a feud and never rewards an early betrayal.
# Weaknesses: a single unlucky opening (or an opponent that opens with a
# defection) locks it into mutual defection for the whole game, and it cannot
# exploit a passive cooperator either.


class MyPlayer:
    """First impression - the full behaviour is described in the file header."""

    def __init__(self, payoff_matrix, number_of_iterations=0):
        self.payoff_matrix = payoff_matrix
        self.number_of_iterations = number_of_iterations
        self.my_moves = []
        self.enemy_moves = []
        self.move_number = 0

    def record_last_moves(self, my, enemy):
        self.my_moves.append(my)
        self.enemy_moves.append(enemy)

    def move(self):
        if self.move_number == 0:
            self.move_number += 1
            return False
        if self.enemy_moves[0]==False:
            self.enemy_moves[0]==True
            return False
        return True
