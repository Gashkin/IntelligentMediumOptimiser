# Medium Intelligence Agent - Project Context

## Project Overview
This is an AI-powered research assistant built with the **Google Agent Development Kit (ADK)**, **FastAPI**, and **React**.

## Tech Stack
- **Backend:** Python 3.10+, Google ADK, FastAPI, Pytest.
- **Frontend:** React (Vite), Tailwind CSS v4, Lucide Icons.
- **APIs:** Google Gemini (LLM), Medium2 via RapidAPI (Data).

## Project Structure
- `/backend/app/`: Contains the ADK Agent definitions and tools.
- `/backend/app/mapper.py`: Logic for the "8 AI Pillars" (Knowledge Map).
- `/backend/app/preference_engine.py`: Logic for User Match Scores.
- `/backend/main.py`: The FastAPI server entry point.
- `/frontend/src/`: React UI components and API bridge.

## The 8 AI Pillars (Knowledge Map)
The agent categorizes all articles into these domains to find knowledge gaps:
1. Agentic AI
2. Reasoning Models
3. Multimodal
4. AI Engineering
5. Embodied AI
6. Edge AI
7. Ethics & Safety
8. Core Research

## Active Tools
- `sync_medium_claps`: Polls Medium for user claps (requires uid/sid).
- `fill_knowledge_gaps`: Scouts Medium for articles in ignored pillars.
- `run_system_health_check`: Runs backend unit tests.

## Security Note
Sensitive keys (Gemini, RapidAPI, Medium Cookies) are stored in `backend/.env` and are ignored by Git.