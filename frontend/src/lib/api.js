const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000";

export async function processInput(userInput) {
  const response = await fetch(`${API_BASE}/process-input`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ user_input: userInput }),
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || "Failed to process input");
  }

  return response.json();
}

export async function runAgent(goal, debateMode = false) {
  try {
    const response = await fetch(`${API_BASE}/run-agent`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ goal, debate_mode: debateMode }),
    });

    if (!response.ok) {
      const text = await response.text();
      let detail = text;
      try {
        const parsed = JSON.parse(text);
        detail = parsed?.detail || text;
      } catch {
        // Keep raw text when response is not JSON.
      }
      throw new Error(detail || "Failed to run agent");
    }

    try {
      return await response.json();
    } catch {
      throw new Error("Invalid response format from backend");
    }
  } catch (error) {
    if (error?.name === "AbortError") {
      throw new Error("Request timed out. Falling back to stream mode.");
    }
    throw error;
  }
}

export async function runAgentStream(goal, debateMode, onEvent) {
  const response = await fetch(`${API_BASE}/run-agent-stream`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ goal, debate_mode: debateMode }),
  });

  if (!response.ok || !response.body) {
    const text = await response.text();
    throw new Error(text || "Failed to start stream");
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const frames = buffer.split("\n\n");
    buffer = frames.pop() || "";

    for (const frame of frames) {
      const line = frame
        .split("\n")
        .find((part) => part.startsWith("data:"));
      if (!line) continue;

      const payload = line.slice(5).trim();
      if (!payload) continue;

      try {
        const parsed = JSON.parse(payload);
        onEvent(parsed);
      } catch {
        // Ignore malformed stream chunks.
      }
    }
  }
}

export async function enableMonitoring(goal, frequency = "weekly", scheduleDate, scheduleTime) {
  const response = await fetch(`${API_BASE}/enable-monitoring`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      goal,
      frequency,
      schedule_date: scheduleDate,
      schedule_time: scheduleTime,
    }),
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || "Failed to enable monitoring");
  }
  return response.json();
}

export async function getMonitoringGoals() {
  const response = await fetch(`${API_BASE}/monitoring-goals`);
  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || "Failed to fetch monitoring goals");
  }
  return response.json();
}

export async function getMonitoringAlerts() {
  const response = await fetch(`${API_BASE}/monitoring-alerts`);
  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || "Failed to fetch monitoring alerts");
  }
  return response.json();
}

export async function runMonitoringNow(goalId) {
  const response = await fetch(`${API_BASE}/run-monitoring-now`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ goal_id: goalId }),
  });
  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || "Failed to run monitoring");
  }
  return response.json();
}
