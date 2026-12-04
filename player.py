# player.py -- "Wary Tit-for-Tat": the current submission (identical logic to
# player_best.py).
#
# move() returns False = COOPERATE and True = DEFECT. The payoff matrix is read
# once in __init__ as reward = my payoff for (C,C), temptation = (D,C),
# punishment = (D,D), sucker = (C,D); my_moves / enemy_moves keep the history.
#
# Rules, checked in this order:
#   1. If defecting gains nothing (reward >= temptation), always cooperate.
#   2. Last round: defect - there is no future left to protect. (Only active
#      when number_of_iterations is passed to the constructor; the sample
#      game_launch.py does not pass it, so the default 0 keeps this rule off.)
#   3. If mutual defection is at least as good as mutual cooperation
#      (punishment >= reward), always defect.
#   4. First round: cooperate.
#   5. Escape the C-D-C-D alternation trap: if the opponent's last four moves
#      are exactly C,D,C,D, our last move was a defection and
#      2*reward > temptation + sucker, cooperate instead of continuing the loop.
#   6. Punish a treacherous opponent: defect if more than 30% of its last 8
#      moves were defections, or - while fewer than 4 rounds have been played -
#      if it has already defected twice.
#   7. Otherwise: copy the opponent's last move (plain Tit-for-Tat).
#
# Strengths: cooperative with nice opponents (C,C every round -> 4 per round),
# punishes exploitation quickly and forgives a single betrayal.
# Weakness: it needs a few rounds to notice a patient opponent that defects
# only rarely.


class MyPlayer:
    """Wary Tit-for-Tat - the full set of rules is described in the file header."""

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

        if self.reward >= self.temptation:
            return False
        if len(self.enemy_moves) == self.number_of_iterations - 1:
            return True
        if self.punishment >= self.reward:
            return True
        if len(self.enemy_moves) == 0:
            return False
        if 2 * self.reward > self.temptation + self.sucker and self.enemy_moves[-4:] == [False, True, False, True] and self.my_moves[-1] == True and len(self.enemy_moves) >= 4:
            return False
        if (trues/len(self.enemy_moves[-8:])>0.3 and len(self.enemy_moves)>=4) or (self.enemy_moves.count(True)>=2 and len(self.enemy_moves)<4):
            return True
        return self.enemy_moves[-1]
