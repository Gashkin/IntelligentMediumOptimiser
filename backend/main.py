import os, pytest, json, sys, logging

sys.path.append(os.path.dirname(__file__))

from fastapi import FastAPI
from google.adk.cli.fast_api import get_fast_api_app
from app.agent import sync_medium_claps as sync_tool
from app.agent import fill_knowledge_gaps as gaps_tool
from app.agent import clear_user_data as clear_tool

# Setup Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

# We added 'web=True' here to fix the TypeError
app = get_fast_api_app(
    agents_dir=os.path.join(os.path.dirname(__file__), "app"), 
    web=True, 
    allow_origins=["*"]
)

@app.get("/health_report")
def health_report():
    # This runs the tests for the React UI dashboard
    logger.info("Running health check...")
    pytest.main(["-q", "--json-report", "--json-report-file=report.json", "tests/"])
    if os.path.exists("report.json"):
        with open("report.json") as f: 
            return json.load(f)
    logger.error("Health report not found after pytest run.")
    return {"error": "Report not found"}

@app.get("/sync_medium_claps")
def sync_medium_claps():
    """
    Active Tool: Polls Medium for user claps.
    """
    logger.info("Endpoint called: /sync_medium_claps")
    return sync_tool()

@app.get("/fill_knowledge_gaps")
def fill_knowledge_gaps():
    """
    Active Tool: Analyzes reading history and fetches popular articles for missing pillars.
    """
    logger.info("Endpoint called: /fill_knowledge_gaps")
    return gaps_tool()

@app.post("/clear_data")
def clear_data():
    """
    Resets the preference engine data.
    """
    logger.info("Endpoint called: /clear_data")
    return clear_tool()