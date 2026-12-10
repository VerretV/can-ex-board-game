import { playerColor } from "../playerColors";
import type { GameState } from "../types";

type Props = {
  gameState: GameState;
  myPlayerId: string;
};

export default function PlayerList({ gameState, myPlayerId }: Props) {
  return (
    <ul className="space-y-3">
      {gameState.players.map((player, index) => {
        const isCurrent = player.id === gameState.current_player_id && gameState.status === "playing";
        const ownedSquares = gameState.board.filter((square) => square.owner_id === player.id);

        return (
          <li
            key={player.id}
            className={`rounded-lg bg-white p-3 ring-1 ${isCurrent ? "ring-2 ring-indigo-500" : "ring-slate-200"} ${player.is_bankrupt ? "opacity-50" : ""}`}
          >
            <div className="flex items-center justify-between">
              <span className="flex items-center gap-2 font-medium">
                <span className={`h-3 w-3 rounded-full ${playerColor(index)}`} />
                {player.name}
                {player.id === myPlayerId && <span className="text-xs text-slate-400">(toi)</span>}
              </span>
              <span className={player.is_bankrupt ? "text-red-600" : ""}>
                {player.is_bankrupt ? "Faillite" : `${player.money} $`}
              </span>
            </div>
            {ownedSquares.length > 0 && (
              <p className="mt-1 text-xs text-slate-500">
                {ownedSquares.map((square) => square.name).join(", ")}
              </p>
            )}
          </li>
        );
      })}
    </ul>
  );
}
