// All calls to the backend live in this file.
import type { Session } from "./types";

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

type JoinResponse = {
  game_code: string;
  player_id: string;
  player_token: string;
};

async function readErrorMessage(response: Response): Promise<string> {
  const body = await response.json().catch(() => null);
  if (typeof body?.detail === "string") {
    return body.detail;
  }
  return `Erreur inattendue (HTTP ${response.status})`;
}

async function postJson(path: string, body: object): Promise<Response> {
  const response = await fetch(`${API_URL}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!response.ok) {
    throw new Error(await readErrorMessage(response));
  }
  return response;
}

function toSession(data: JoinResponse): Session {
  return { gameCode: data.game_code, playerId: data.player_id, playerToken: data.player_token };
}

export async function createGame(playerName: string): Promise<Session> {
  const response = await postJson("/api/games", { player_name: playerName });
  return toSession(await response.json());
}

export async function joinGame(gameCode: string, playerName: string): Promise<Session> {
  const response = await postJson(`/api/games/${gameCode}/players`, { player_name: playerName });
  return toSession(await response.json());
}

export async function startGame(session: Session): Promise<void> {
  await postJson(`/api/games/${session.gameCode}/start`, { player_token: session.playerToken });
}

export async function playTurn(session: Session): Promise<void> {
  await postJson(`/api/games/${session.gameCode}/turns`, { player_token: session.playerToken });
}

export function gameUpdatesUrl(gameCode: string): string {
  const wsUrl = API_URL.replace(/^http/, "ws");
  return `${wsUrl}/api/games/${gameCode}/ws`;
}

