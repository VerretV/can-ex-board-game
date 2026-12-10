import { playerColor } from "../playerColors";
import type { Player, Square } from "../types";

// The 16 squares are drawn around a 5x5 grid, clockwise from the top-left corner.
// Each entry is [row, column] for the square at that index.
const GRID_POSITIONS: [number, number][] = [
  [1, 1], [1, 2], [1, 3], [1, 4], [1, 5], // top row, left to right
  [2, 5], [3, 5], [4, 5],                 // right column, top to bottom
  [5, 5], [5, 4], [5, 3], [5, 2], [5, 1], // bottom row, right to left
  [4, 1], [3, 1], [2, 1],                 // left column, bottom to top
];

type Props = {
  board: Square[];
  players: Player[];
};

export default function Board({ board, players }: Props) {
  function playerIndex(playerId: string): number {
    return players.findIndex((player) => player.id === playerId);
  }

  return (
    <div className="grid aspect-square grid-cols-5 grid-rows-5 gap-1">
      {board.map((square) => {
        const [row, column] = GRID_POSITIONS[square.index];
        const playersHere = players.filter(
          (player) => player.position === square.index && !player.is_bankrupt,
        );

        return (
          <div
            key={square.index}
            style={{ gridRow: row, gridColumn: column }}
            className="flex flex-col justify-between rounded-lg bg-white p-1.5 text-xs ring-1 ring-slate-200"
          >
            <div>
              <p className="font-medium leading-tight">{square.name}</p>
              {square.price !== null && (
                <p className="text-slate-500">
                  {square.price} $ · loyer {square.rent} $
                </p>
              )}
            </div>

            <div className="flex items-center justify-between">
              <div className="flex gap-0.5">
                {playersHere.map((player) => (
                  <span
                    key={player.id}
                    title={player.name}
                    className={`h-3 w-3 rounded-full ring-2 ring-white ${playerColor(playerIndex(player.id))}`}
                  />
                ))}
              </div>
              {square.owner_id && (
                <span
                  title="Propriétaire"
                  className={`h-1.5 w-6 rounded-full ${playerColor(playerIndex(square.owner_id))}`}
                />
              )}
            </div>
          </div>
        );
      })}
    </div>
  );
}
