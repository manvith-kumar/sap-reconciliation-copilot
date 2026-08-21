const API_URL =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export async function sendChatMessage(question) {
  const response = await fetch(`${API_URL}/api/chat`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Accept": "application/json",
    },
    body: JSON.stringify({
      question: question,
    }),
  });

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(
      `Backend returned ${response.status}: ${errorText}`
    );
  }

  return await response.json();
}

export async function checkBackendHealth() {
  const response = await fetch(`${API_URL}/health`);

  if (!response.ok) {
    throw new Error("Backend health check failed");
  }

  return await response.json();
}