import { startGame } from "../api";
import { playerColor } from "../playerColors";
import { shareLink } from "../session";
import type { GameState, Session } from "../types";
import { useAction } from "../useAction";

type Props = {
  gameState: GameState;
  session: Session;
};

export default function LobbyScreen({ gameState, session }: Props) {
  const { run, isPending, errorMessage } = useAction();
  const isHost = session.playerId === gameState.host_id;

  function handleStart() {
    run(() => startGame(session));
  }

  return (
    <div className="mx-auto max-w-sm space-y-6 rounded-2xl bg-white p-6 shadow-sm ring-1 ring-slate-200">
      <div>
        <p className="text-sm text-slate-500">Code de la partie</p>
        <p className="text-4xl font-bold tracking-widest">{gameState.code}</p>
        <p className="mt-2 break-all text-sm text-slate-500">
          Lien à partager : <span className="text-indigo-600">{shareLink(gameState.code)}</span>
        </p>
      </div>

      <ul className="space-y-2">
        {gameState.players.map((player, index) => (
          <li key={player.id} className="flex items-center gap-2">
            <span className={`h-3 w-3 rounded-full ${playerColor(index)}`} />
            {player.name}
            {player.id === gameState.host_id && <span className="text-xs text-slate-400">(hôte)</span>}
          </li>
        ))}
      </ul>

      {isHost ? (
        <button
          onClick={handleStart}
          disabled={gameState.players.length < 2 || isPending}
          className="w-full rounded-lg bg-indigo-600 px-4 py-2 font-medium text-white hover:bg-indigo-700 disabled:opacity-50"
        >
          Démarrer la partie
        </button>
      ) : (
        <p className="text-sm text-slate-500">En attente du démarrage par l'hôte…</p>
      )}

      {errorMessage && (
        <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
          {errorMessage}
        </p>
      )}
    </div>
  );
}
