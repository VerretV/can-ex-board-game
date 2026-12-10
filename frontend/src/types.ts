// Same shapes as backend/app/api/dto.py.

export type GameStatus = "waiting" | "playing" | "finished";

export type Square = {
  index: number;
  name: string;
  price: number | null;
  rent: number | null;
  owner_id: string | null;
};

export type Player = {
  id: string;
  name: string;
  money: number;
  position: number;
  is_bankrupt: boolean;
};

export type GameState = {
  code: string;
  status: GameStatus;
  host_id: string;
  current_player_id: string;
  winner_id: string | null;
  players: Player[];
  board: Square[];
  events: string[];
};

/** What this browser tab knows about its own player. */
export type Session = {
  gameCode: string;
  playerId: string;
  playerToken: string;
};
