import os
import json
from datetime import datetime
LEADERBOARD_FILE_PATH = "leaderboard.json" 


class Leaderboard:
    def __init__(self, file_path):
        self.file_path = file_path
        self.leaderboard = self.load_leaderboard()

    def load_leaderboard(self):
        if os.path.exists(self.file_path):
            with open(self.file_path, "r") as f:
                return json.load(f)
        return []
    
    def save_leaderboard(self):
        with open(self.file_path, "w") as f:
            json.dump(self.leaderboard, f )

    def update_leaderboard(self, score:int):
        timestamp = datetime.now().strftime("%d/%m/%Y")
        new_entry = {"date": timestamp, "score": score}
        self.leaderboard.append(new_entry)
        self.save_leaderboard()

    def get_top_scores(self, amount:int):
        sorted_data = sorted(self.leaderboard, key=lambda  x: x['score'], reverse = True)
        return sorted_data[:amount]

leaderboard = Leaderboard(LEADERBOARD_FILE_PATH)

leaderboard.update_leaderboard(1000)

for i, v in enumerate(leaderboard.leaderboard):
    print(f"{v['date']} - {v['score']}")

