class Player:
    def __init__(self, user_id, level=1, xp=0, badges=None, history=None):
        self.user_id = user_id
        self.level = level
        self.xp = xp
        self.badges = badges if badges else []
        self.history = history if history else {"correct": 0, "incorrect": 0}

    def level_up(self):
        self.level += 1

    def add_xp(self, amount):
        self.xp += amount
        if self.xp >= self.level * 10:
            self.xp -= self.level * 10
            self.level_up()
            return True
        return False

    def add_badge(self, badge):
        if badge not in self.badges:
            self.badges.append(badge)

    def record_answer(self, correct: bool):
        if correct:
            self.history["correct"] += 1
        else:
            self.history["incorrect"] += 1
