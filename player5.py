# player5.py -- player4 rewritten in terms of the payoff matrix; the extra rules
# still never fire, so the result is again plain Tit-for-Tat.
#
# move() returns False = COOPERATE and True = DEFECT. In __init__ the matrix is
# unpacked as reward = (C,C), temptation = (D,C), punishment = (D,D),
# sucker = (C,D).
#
# Behaviour:
#   1. Round 1: cooperate.
#   2. Every later round: cooperate if the opponent's last move was a
#      cooperation, otherwise defect.
#
# Dead code in move():
#   * `len(self.enemy_moves) == self.number_of_iterations` is unreachable: at
#     decision time the history is always one move shorter than the number of
#     rounds already played, so it can never reach the total.
#   * `falses // len(self.enemy_moves) > 0.3` uses integer division, so it is 0
#     unless every opponent move was a defection - the >30% punishment rule is
#     effectively off.
#   * The two matrix guards are false for the standard matrix (4,6,2,1), because
#     4 >= 6 and 2 >= 4 are both false.


class MyPlayer:
    """Payoff-aware Tit-for-Tat with dead-code extras - see the file header."""

    def __init__(self, payoff_matrix, number_of_iterations=0):
        self.payoff_matrix = payoff_matrix
        self.number_of_iterations = number_of_iterations
        self.my_moves = []
        self.enemy_moves = []
        self.reward = payoff_matrix[0][0][0] # Nobody sucked (F F)
        self.temptation = payoff_matrix[1][0][0] # Enemy sucked (F T)
        self.punishment = payoff_matrix[1][1][0] # We both sucked (T T)
        self.sucker = payoff_matrix[0][1][0] # Player sucked (T F)

    def record_last_moves(self, my, enemy):
        self.my_moves.append(my)
        self.enemy_moves.append(enemy)

    def move(self):
        falses=self.enemy_moves[-8:].count(False)
        trues=self.enemy_moves.count(True)
        if self.reward >= self.temptation:
            return False
        if self.punishment >= self.reward:
            return True
        if len(self.enemy_moves)==self.number_of_iterations:
            return False
        if len(self.enemy_moves) == 0:
            return False
        if falses//len(self.enemy_moves)>0.3:
            return False
        if self.enemy_moves[-1]==False:
            return False
        return True
