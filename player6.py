# player6.py -- a would-be "wary Tit-for-Tat" that collapses into always
# cooperating.
#
# move() returns False = COOPERATE and True = DEFECT. In __init__ the matrix is
# unpacked as reward = (C,C), temptation = (D,C), punishment = (D,D),
# sucker = (C,D).
#
# Behaviour with the standard matrix ((4,4),(1,6)),((6,1),(2,2)):
#   reward=4, temptation=6, punishment=2, sucker=1, so
#   `2 * reward > temptation + sucker` becomes 8 > 7 and is *always* true. The
#   method therefore returns COOPERATE in every round after the first one: the
#   player is AllC (always cooperate).
#
# Why: the intended "forgive, because mutual cooperation beats alternating
# exploitation" test was not guarded by anything about the opponent, so it
# short-circuits every rule that follows it - the >30% defection punishment
# included. Only the two degenerate-matrix guards (reward >= temptation,
# punishment >= reward) can override it.
#
# Strengths: excellent against always-cooperate, keeps any peace that exists.
# Weaknesses: catastrophic against always-defect - it is exploited for the
# temptation payoff in every single round and never retaliates.


class MyPlayer:
    """Accidental always-cooperate - see the file header for the reasoning."""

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
        if 2 * self.reward > self.temptation + self.sucker:
            return False
        if falses/len(self.enemy_moves)>0.3:
            return False
        if self.enemy_moves[-1]==False:
            return False
        return True
