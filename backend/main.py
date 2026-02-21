import os, pytest, json
from fastapi import FastAPI
from google.adk.cli.fast_api import get_fast_api_app

# We added 'web=True' here to fix the TypeError
app = get_fast_api_app(
    agents_dir=os.path.join(os.path.dirname(__file__), "app"), 
    web=True, 
    allow_origins=["*"]
)

@app.get("/health_report")
def health_report():
    # This runs the tests for the React UI dashboard
    pytest.main(["-q", "--json-report", "--json-report-file=report.json", "tests/"])
    if os.path.exists("report.json"):
        with open("report.json") as f: 
            return json.load(f)
    return {"error": "Report not found"}