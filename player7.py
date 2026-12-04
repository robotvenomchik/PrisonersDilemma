# player7.py -- a copycat whose remaining rules are all overridden, so it ends
# up cooperating once and then defecting for ever.
#
# move() returns False = COOPERATE and True = DEFECT. In __init__ the matrix is
# unpacked as reward = (C,C), temptation = (D,C), punishment = (D,D),
# sucker = (C,D).
#
# Behaviour with the standard matrix ((4,4),(1,6)),((6,1),(2,2)):
#   1. Round 1: cooperate.
#   2. Every later round: defect.
#
# Why: the last two statements of move() are `if trues/len(...) > 0.3: return
# True` and an unconditional `return True`, so after the first round *every*
# surviving path returns DEFECT. The >30% punishment rule, the C-D-C-D
# forgiveness rule and the (already unreachable) `len == number_of_iterations`
# branch have no effect at all.
#
# Strengths: none against a retaliating opponent.
# Weaknesses: it turns a cooperative game into permanent mutual defection
# (2 per round instead of 4).


class MyPlayer:
    """Cooperator-then-defector - see the file header for the reasoning."""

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
        trues=self.enemy_moves[-8:].count(True)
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
        return True
