# player10.py -- "Wary Tit-for-Tat", version 3: player9 plus a special rule for
# short games, where the 8-move memory is still empty.
#
# move() returns False = COOPERATE and True = DEFECT. In __init__ the matrix is
# unpacked as reward = (C,C), temptation = (D,C), punishment = (D,D),
# sucker = (C,D).
#
# Rules, checked in this order:
#   1. Last round: defect (active only when number_of_iterations is passed; the
#      sample game_launch.py does not pass it, so with the default 0 it never
#      fires).
#   2. Degenerate matrices: cooperate if reward >= temptation, defect if
#      punishment >= reward (both false for the standard matrix).
#   3. First round: cooperate.
#   4. Escape the C-D-C-D alternation trap (needs at least 4 rounds of history
#      and 2*reward > temptation + sucker).
#   5. Punish: defect if more than 30% of the opponent's last 8 moves were
#      defections; while fewer than 4 rounds have been played, defect as soon as
#      the opponent has defected twice (the short-game rule, new in this
#      version).
#   6. Otherwise: copy the opponent's last move (plain Tit-for-Tat).
#
# `len(self.enemy_moves)==self.number_of_iterations` is dead code - at decision
# time the history is always one move shorter than the number of rounds played.
#
# With the standard matrix the behaviour is identical to player.py and
# player_best.py; the difference between them is only this dead branch.


class MyPlayer:
    """Wary Tit-for-Tat v3 - the full set of rules is in the file header."""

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
        if (trues/len(self.enemy_moves[-8:])>0.3 and len(self.enemy_moves)>=4) or (self.enemy_moves.count(True)>=2 and len(self.enemy_moves)<4):
            return True
        return self.enemy_moves[-1]
