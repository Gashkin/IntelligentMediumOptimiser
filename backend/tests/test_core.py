from app.mapper import evaluate_knowledge_gaps
from app.preference_engine import PreferenceEngine
import os
def test_mapper():
    res = evaluate_knowledge_gaps(["agents"])
    assert res["coverage"]["Agentic AI"] > 0
def test_preference():
    p = PreferenceEngine("test.json")
    assert p.calculate_match_score(["AI"]) == 50
    if os.path.exists("test.json"): os.remove("test.json")
