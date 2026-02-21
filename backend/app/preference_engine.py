import json, os
from collections import Counter
class PreferenceEngine:
    def __init__(self, feedback_file="feedback.json"):
        self.feedback_file = feedback_file
        if not os.path.exists(feedback_file):
            with open(feedback_file, 'w') as f: json.dump({"liked_tags": [], "disliked_tags": []}, f)
        with open(feedback_file, 'r') as f: self.interests = json.load(f)
    def update_preferences(self, tags, liked=True):
        key = "liked_tags" if liked else "disliked_tags"
        self.interests[key].extend(tags)
        with open(self.feedback_file, 'w') as f: json.dump(self.interests, f)
    def calculate_match_score(self, tags):
        liked = Counter(self.interests["liked_tags"])
        score = 50
        for t in tags:
            if t in liked: score += 15
        return min(score, 100)
