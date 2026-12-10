// One color per player, in join order (4 players maximum).
const PLAYER_COLORS = ["bg-red-500", "bg-blue-500", "bg-green-500", "bg-amber-500"];

export function playerColor(playerIndex: number): string {
  return PLAYER_COLORS[playerIndex];
}
