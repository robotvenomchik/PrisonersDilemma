# player9.py -- "Wary Tit-for-Tat", version 2: same idea as player8 with the
# last-round check duplicated and the C-D-C-D forgiveness rule moved in front of
# the 30% punishment test.
#
# move() returns False = COOPERATE and True = DEFECT. In __init__ the matrix is
# unpacked as reward = (C,C), temptation = (D,C), punishment = (D,D),
# sucker = (C,D).
#
# Rules, checked in this order:
#   1. Last round: defect (written twice - the second copy of this branch is
#      redundant). Active only when number_of_iterations is passed; the sample
#      game_launch.py does not pass it, so with the default 0 it never fires.
#   2. Degenerate matrices: cooperate if reward >= temptation, defect if
#      punishment >= reward (both false for the standard matrix).
#   3. First round: cooperate.
#   4. Escape the C-D-C-D alternation trap (needs at least 4 rounds of history
#      and 2*reward > temptation + sucker).
#   5. Punish: defect if more than 30% of the opponent's last 8 moves were
#      defections.
#   6. Otherwise: copy the opponent's last move (plain Tit-for-Tat).
#
# `len(self.enemy_moves)==self.number_of_iterations` is dead code - at decision
# time the history is always one move shorter than the number of rounds played.
#
# With the standard matrix this player behaves exactly like player8 and player10.


class MyPlayer:
    """Wary Tit-for-Tat v2 - the full set of rules is in the file header."""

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
        trues=self.enemy_moves[-8:].count(True)
        if len(self.enemy_moves) == self.number_of_iterations - 1 and self.reward >= self.temptation:
            return True
        if len(self.enemy_moves) == self.number_of_iterations - 1:
            return True
        if self.reward >= self.temptation:
            return False
        if self.punishment >= self.reward:
            return True
        if len(self.enemy_moves)==self.number_of_iterations:
            return False
        if len(self.enemy_moves) == 0:
            return False
        if 2 * self.reward > self.temptation + self.sucker and self.enemy_moves[-4:] == [False, True, False, True] and self.my_moves[-1] == True and len(self.enemy_moves) >= 4:
            return False
        if trues/len(self.enemy_moves[-8:])>0.3:
            return True
        return self.enemy_moves[-1]
