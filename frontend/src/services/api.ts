const API_BASE = import.meta.env.VITE_API_BASE ?? "http://localhost:8000";

export type SimulateGiftPayload = {
  username: string;
  display_name: string;
  gift_name: string;
  quantity: number;
  gift_id?: string;
  coins: number;
  forced_rarity?: string | null;
};

export async function simulateGift(payload: SimulateGiftPayload) {
  const response = await fetch(`${API_BASE}/simulation/gift`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    throw new Error(`Simulation failed: ${response.status}`);
  }

  return response.json();
}

export async function getAdminState() {
  const response = await fetch(`${API_BASE}/admin/state`);
  if (!response.ok) {
    throw new Error(`State failed: ${response.status}`);
  }
  return response.json();
}

export async function setQueuePaused(paused: boolean) {
  const response = await fetch(`${API_BASE}/admin/queue/${paused ? "pause" : "resume"}`, {
    method: "POST",
  });
  if (!response.ok) {
    throw new Error(`Queue update failed: ${response.status}`);
  }
  return response.json();
}

export async function forceHatch(eggId?: string) {
  const response = await fetch(`${API_BASE}/admin/eggs/force-hatch`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ egg_id: eggId ?? null }),
  });
  if (!response.ok) {
    throw new Error(`Force hatch failed: ${response.status}`);
  }
  return response.json();
}

export async function removeAnimal(animalId: string) {
  const response = await fetch(`${API_BASE}/admin/animals/remove`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ animal_id: animalId }),
  });
  if (!response.ok) {
    throw new Error(`Remove animal failed: ${response.status}`);
  }
  return response.json();
}

export async function resetSession() {
  const response = await fetch(`${API_BASE}/admin/session/reset`, { method: "POST" });
  if (!response.ok) {
    throw new Error(`Reset failed: ${response.status}`);
  }
  return response.json();
}

export async function broadcastStateSync() {
  const response = await fetch(`${API_BASE}/admin/state/sync`, { method: "POST" });
  if (!response.ok) {
    throw new Error(`Sync failed: ${response.status}`);
  }
  return response.json();
}

export function liveWebSocketUrl() {
  const apiUrl = new URL(API_BASE);
  apiUrl.protocol = apiUrl.protocol === "https:" ? "wss:" : "ws:";
  apiUrl.pathname = "/ws/live";
  return apiUrl.toString();
}
