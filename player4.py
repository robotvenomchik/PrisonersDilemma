# player4.py -- "Tit-for-Tat with two rules that never fire".
#
# move() returns False = COOPERATE and True = DEFECT.
#
# Behaviour:
#   1. Round 1: cooperate.
#   2. Every later round: cooperate if the opponent's last move was a
#      cooperation, otherwise defect - i.e. plain Tit-for-Tat.
#
# Dead code in move():
#   * `self.move_number == self.number_of_iterations` can never be true:
#     move_number is incremented only once, inside the first-round branch, and
#     the sample game_launch.py does not pass number_of_iterations at all
#     (it stays 0).
#   * `falses // len(self.enemy_moves) > 0.3` uses integer division, so the
#     quotient is 0 unless *every* opponent move was a defection. The intended
#     "stop cooperating once the opponent betrays more than 30% of the time"
#     rule is therefore effectively switched off.


class MyPlayer:
    """Tit-for-Tat with dead-code extras - see the file header."""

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
        falses=self.enemy_moves.count(False)
        trues=self.enemy_moves.count(True)
        if self.move_number==self.number_of_iterations:
            return False
        if self.move_number == 0:
            self.move_number += 1
            return False
        if falses//len(self.enemy_moves)>0.3:
            return False
        if self.enemy_moves[-1]==False:
            return False
        return True
