# player3.py -- "Tit-for-Tat": cooperate first, then copy the opponent's last
# move.
#
# move() returns False = COOPERATE and True = DEFECT.
#
# Behaviour:
#   1. Round 1: cooperate.
#   2. Every later round: play exactly what the opponent played in the previous
#      round.
#
# This is the classic Axelrod strategy: nice (never the first to defect),
# retaliatory (a defection is punished at once) and forgiving (one cooperation
# buys immediate forgiveness).
#
# Weaknesses: it echoes the opponent's mistakes - a single accidental defection
# starts a chain of mutual punishment - and an opponent alternating C,D,C,D
# keeps it alternating for ever (it splits the round payoffs 4/6 and 1/2 instead
# of settling on 4/4).


class MyPlayer:
    """Tit-for-Tat - the full behaviour is described in the file header."""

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
        if self.enemy_moves[-1]==False:
            return False
        return True
