import { useEffect, useState } from "react";
import { gameUpdatesUrl } from "./api";
import type { GameState } from "./types";

// Close code sent by the backend when the game does not exist.
// Same value as GAME_NOT_FOUND_CLOSE_CODE in backend/app/api/routes.py.
const GAME_NOT_FOUND_CLOSE_CODE = 4404;

/** Where the connection to the game stands. Only "connected" has a game state to show. */
export type GameConnection =
  | { status: "connecting" }
  | { status: "connected"; gameState: GameState }
  | { status: "not_found" } // The game does not exist, e.g. the server restarted.
  | { status: "lost" }; // The connection closed for another reason (network, server down).

/** Opens a WebSocket to the game and returns the latest state sent by the server. */
export function useGameState(gameCode: string): GameConnection {
  const [connection, setConnection] = useState<GameConnection>({ status: "connecting" });

  useEffect(() => {
    const socket = new WebSocket(gameUpdatesUrl(gameCode));
    socket.onmessage = (message) => {
      setConnection({ status: "connected", gameState: JSON.parse(message.data) });
    };
    socket.onclose = (event) => {
      setConnection({ status: event.code === GAME_NOT_FOUND_CLOSE_CODE ? "not_found" : "lost" });
    };

    // When the component is removed, close the connection. Remove the handlers first:
    // this close is expected and must not be shown as a lost connection.
    return () => {
      socket.onmessage = null;
      socket.onclose = null;
      socket.close();
    };
  }, [gameCode]);

  return connection;
}
