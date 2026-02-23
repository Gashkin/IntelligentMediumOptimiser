import logging

logger = logging.getLogger(__name__)

AI_ROADMAP = {
    "Agentic AI": ["agents", "autonomous", "adk", "langgraph"],
    "Reasoning": ["reasoning", "logic", "o1", "o3"],
    "Multimodal": ["vision", "video", "multimodal"],
    "AI Engineering": ["rag", "vector", "deployment", "mlops"],
    "Embodied AI": ["robotics", "drones", "hardware"],
    "Edge AI": ["slm", "local", "edge"],
    "Ethics": ["safety", "bias", "regulation"],
    "Core Research": ["transformers", "math", "attention"]
}
def evaluate_knowledge_gaps(liked_tags):
    coverage = {pillar: 0 for pillar in AI_ROADMAP}
    for tag in liked_tags:
        for pillar, keywords in AI_ROADMAP.items():
            if any(k in tag.lower() for k in keywords):
                coverage[pillar] += 1
    gaps = [p for p, count in coverage.items() if count == 0]
    logger.info(f"Knowledge Gap Analysis: Found {len(gaps)} gaps out of {len(AI_ROADMAP)} pillars.")
    return {"coverage": coverage, "ignored_areas": gaps, "status": "Ready"}
