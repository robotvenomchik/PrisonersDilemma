# player1.py -- "Sucker punch": cooperate once, then always defect.
#
# move() returns False = COOPERATE and True = DEFECT.
#
# Behaviour:
#   1. Round 1: cooperate, to look harmless and collect the reward R.
#   2. Every later round: defect, hoping the opponent keeps cooperating so the
#      temptation payoff T is collected instead of R.
#
# The opponent's history is never examined; move_number is used only to
# recognise the first round.
#
# Strengths: against a never-retaliating cooperator it earns T in every round
# after the first one.
# Weaknesses: any opponent that punishes defection turns the rest of the game
# into mutual defection (D,D) - the worst sustainable outcome - and it can
# never recover from that.


class MyPlayer:
    """Sucker punch - the full behaviour is described in the file header."""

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
        return True
