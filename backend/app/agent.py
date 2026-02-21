from google.adk.agents import Agent

# This is the "medium_intel_agent" the React frontend is looking for
medium_intel_agent = Agent(
    name="medium_intel_agent",
    model="gemini-2.0-flash",
    instruction="You are a helpful Medium research assistant."
)

@medium_intel_agent.tool
def sync_medium_claps():
    return "Syncing logic active!"