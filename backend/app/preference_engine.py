import json, os
import logging
from collections import Counter

logger = logging.getLogger(__name__)

class PreferenceEngine:
    def __init__(self, feedback_file="feedback.json"):
        self.feedback_file = feedback_file
        if not os.path.exists(feedback_file):
            logger.info(f"Creating new feedback file: {feedback_file}")
            with open(feedback_file, 'w') as f: json.dump({"liked_tags": [], "disliked_tags": []}, f)
        with open(feedback_file, 'r') as f: self.interests = json.load(f)
    def update_preferences(self, tags, liked=True):
        key = "liked_tags" if liked else "disliked_tags"
        logger.info(f"Updating preferences: Adding {len(tags)} tags to {key}")
        self.interests[key].extend(tags)
        with open(self.feedback_file, 'w') as f: json.dump(self.interests, f)
    def calculate_match_score(self, tags):
        liked_counts = Counter(self.interests["liked_tags"])
        disliked_set = set(self.interests["disliked_tags"])
        score = 50  # Start neutral
        for t in tags:
            if t in disliked_set:
                score -= 25  # Significant penalty
            elif t in liked_counts:
                score += (5 * liked_counts[t])  # Weighted reward based on frequency
        return max(0, min(score, 100))
