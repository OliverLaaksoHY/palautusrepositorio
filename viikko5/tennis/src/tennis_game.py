

class TennisGame:
    POINT_LABELS = ["Love", "Fifteen", "Thirty", "Forty"]

    def __init__(self, player1_name, player2_name):
        self.player1_name = player1_name
        self.player2_name = player2_name
        self.player1_score = 0
        self.player2_score = 0

    def won_point(self, player_name):
        if player_name == self.player1_name:
            self.player1_score += 1
        elif player_name == self.player2_name:
            self.player2_score += 1
        else:
            raise ValueError(f"Unknown player name: {player_name}")

    def _equal_score(self):
        if self.player1_score < 3:
            return f"{self.POINT_LABELS[self.player1_score]}-All"
        return "Deuce"

    def _advantage_or_win_score(self):
        score_difference = self.player1_score - self.player2_score

        if score_difference == 1:
            return f"Advantage {self.player1_name}"
        if score_difference == -1:
            return f"Advantage {self.player2_name}"
        if score_difference >= 2:
            return f"Win for {self.player1_name}"
        return f"Win for {self.player2_name}"

    def get_score(self):
        if self.player1_score == self.player2_score:
            return self._equal_score()
        if self.player1_score >= 4 or self.player2_score >= 4:
            return self._advantage_or_win_score()
        return f"{self.POINT_LABELS[self.player1_score]}-{self.POINT_LABELS[self.player2_score]}"

