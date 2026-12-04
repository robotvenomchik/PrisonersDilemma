# player8.py -- "Wary Tit-for-Tat", version 1: Tit-for-Tat plus a memory of the
# last 8 moves, a punishment threshold, forgiveness of the C-D-C-D trap and an
# end-game defection.
#
# move() returns False = COOPERATE and True = DEFECT. In __init__ the matrix is
# unpacked as reward = (C,C), temptation = (D,C), punishment = (D,D),
# sucker = (C,D).
#
# Rules, checked in this order:
#   1. Degenerate matrices: cooperate if reward >= temptation, defect if
#      punishment >= reward (both false for the standard matrix).
#   2. Last round: defect - there is no future left to protect. Guarded by
#      `number_of_iterations > 0`, and the sample game_launch.py does not pass
#      the value, so with the default 0 this rule never fires.
#   3. First round: cooperate.
#   4. Escape the C-D-C-D alternation trap: if the opponent's last four moves
#      are exactly C,D,C,D, our last move was a defection and
#      2*reward > temptation + sucker, cooperate instead of continuing the loop.
#   5. Punish: defect if more than 30% of the opponent's last 8 moves were
#      defections.
#   6. Otherwise: copy the opponent's last move (plain Tit-for-Tat).
#
# Strengths: nice, retaliatory, forgiving, and hard to exploit for long.
# Weaknesses: it needs up to 8 rounds of evidence before punishing, so a patient
# defector still gets paid several times.


class MyPlayer:
    """Wary Tit-for-Tat v1 - the full set of rules is in the file header."""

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
        trues = self.enemy_moves[-8:].count(True)
        if self.reward >= self.temptation:
            return False
        if self.punishment >= self.reward:
            return True
        if self.number_of_iterations > 0 and len(self.enemy_moves) == self.number_of_iterations - 1:
            return True
        if len(self.enemy_moves) == 0:
            return False
        if len(self.enemy_moves) >= 4 and 2 * self.reward > self.temptation + self.sucker and self.enemy_moves[-4:] == [False, True, False, True] and self.my_moves[-1] == True:
            return False
        if trues / len(self.enemy_moves[-8:]) > 0.3:
            return True
        return self.enemy_moves[-1]
