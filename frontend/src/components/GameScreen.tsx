import { playTurn } from "../api";
import type { GameState, Session } from "../types";
import { useAction } from "../useAction";
import Board from "./Board";
import EventLog from "./EventLog";
import PlayerList from "./PlayerList";

type Props = {
  gameState: GameState;
  session: Session;
};

export default function GameScreen({ gameState, session }: Props) {
  const { run, isPending, errorMessage } = useAction();

  const isMyTurn = gameState.status === "playing" && gameState.current_player_id === session.playerId;
  const currentPlayer = gameState.players.find((player) => player.id === gameState.current_player_id);
  const winner = gameState.players.find((player) => player.id === gameState.winner_id);

  function handleRollDice() {
    run(() => playTurn(session));
  }

  return (
    <div className="mx-auto grid max-w-5xl gap-6 md:grid-cols-[1fr_280px]">
      <Board board={gameState.board} players={gameState.players} />

      <aside className="space-y-6">
        <div className="rounded-lg bg-white p-4 ring-1 ring-slate-200">
          {winner ? (
            <p className="text-lg font-semibold">🏆 {winner.name} gagne la partie !</p>
          ) : isMyTurn ? (
            <button
              onClick={handleRollDice}
              disabled={isPending}
              className="w-full rounded-lg bg-indigo-600 px-4 py-3 font-medium text-white hover:bg-indigo-700 disabled:opacity-50"
            >
              Lancer le dé
            </button>
          ) : (
            <p className="text-slate-600">Au tour de {currentPlayer?.name}…</p>
          )}
          {errorMessage && <p className="mt-2 text-sm text-red-700">{errorMessage}</p>}
        </div>

        <PlayerList gameState={gameState} myPlayerId={session.playerId} />

        <div>
          <h2 className="mb-2 font-medium">Événements</h2>
          <EventLog events={gameState.events} />
        </div>
      </aside>
    </div>
  );
}
