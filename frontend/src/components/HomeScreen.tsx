import { useState } from "react";
import type { FormEvent } from "react";
import { createGame, joinGame } from "../api";
import type { Session } from "../types";
import { useAction } from "../useAction";

type Props = {
  initialGameCode: string | null;
  onJoined: (session: Session) => void;
};

export default function HomeScreen({ initialGameCode, onJoined }: Props) {
  const [playerName, setPlayerName] = useState("");
  const [gameCode, setGameCode] = useState(initialGameCode ?? "");
  const { run, isPending, errorMessage } = useAction();

  const hasName = playerName.trim() !== "";
  const hasCode = gameCode.trim() !== "";

  function handleCreate() {
    run(async () => onJoined(await createGame(playerName.trim())));
  }

  function handleJoin(event: FormEvent) {
    event.preventDefault();
    run(async () => onJoined(await joinGame(gameCode.trim().toUpperCase(), playerName.trim())));
  }

  return (
    <div className="mx-auto max-w-sm space-y-6 rounded-2xl bg-white p-6 shadow-sm ring-1 ring-slate-200">
      <h1 className="text-2xl font-semibold">Jeu de propriétés</h1>

      <label className="block">
        <span className="text-sm text-slate-600">Ton nom</span>
        <input
          value={playerName}
          onChange={(event) => setPlayerName(event.target.value)}
          maxLength={20}
          className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2"
        />
      </label>

      <button
        onClick={handleCreate}
        disabled={!hasName || isPending}
        className="w-full rounded-lg bg-indigo-600 px-4 py-2 font-medium text-white hover:bg-indigo-700 disabled:opacity-50"
      >
        Créer une partie
      </button>

      <form onSubmit={handleJoin} className="flex gap-2 border-t border-slate-100 pt-6">
        <input
          value={gameCode}
          onChange={(event) => setGameCode(event.target.value)}
          placeholder="Code"
          aria-label="Code de la partie"
          maxLength={4}
          className="w-24 rounded-lg border border-slate-300 px-3 py-2 uppercase"
        />
        <button
          type="submit"
          disabled={!hasName || !hasCode || isPending}
          className="flex-1 rounded-lg border border-indigo-600 px-4 py-2 font-medium text-indigo-600 hover:bg-indigo-50 disabled:opacity-50"
        >
          Rejoindre
        </button>
      </form>

      {errorMessage && (
        <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
          {errorMessage}
        </p>
      )}
    </div>
  );
}
