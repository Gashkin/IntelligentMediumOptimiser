const API_BASE = "http://localhost:8000";

export const mediumApi = {
  sync: async () => {
    const response = await fetch(`${API_BASE}/sync_medium_claps`);
    if (!response.ok) {
      throw new Error("Failed to sync claps");
    }
    return response.json();
  },
  analyzeGaps: async () => {
    const response = await fetch(`${API_BASE}/fill_knowledge_gaps`);
    if (!response.ok) {
      throw new Error("Failed to analyze gaps");
    }
    return response.json();
  },
  clearData: async () => {
    const response = await fetch(`${API_BASE}/clear_data`, { method: "POST" });
    return response.json();
  },
};