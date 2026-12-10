import { useState } from "react";
import GameScreen from "./components/GameScreen";
import HomeScreen from "./components/HomeScreen";
import LobbyScreen from "./components/LobbyScreen";
import {
  clearGameCodeFromUrl,
  clearSession,
  loadSession,
  readGameCodeFromUrl,
  saveSession,
  writeGameCodeToUrl,
} from "./session";
import type { Session } from "./types";
import { useGameState } from "./useGameState";

export default function App() {
  const gameCodeInUrl = readGameCodeFromUrl();
  const [session, setSession] = useState<Session | null>(
    gameCodeInUrl ? loadSession(gameCodeInUrl) : null,
  );

  function handleJoined(newSession: Session) {
    saveSession(newSession);
    writeGameCodeToUrl(newSession.gameCode);
    setSession(newSession);
  }

  function handleLeave(gameCode: string) {
    clearSession(gameCode);
    clearGameCodeFromUrl();
    setSession(null);
  }

  return (
    <div className="min-h-screen bg-slate-100 px-4 py-10 text-slate-900">
      {session ? (
        <CurrentGame session={session} onLeave={() => handleLeave(session.gameCode)} />
      ) : (
        <HomeScreen initialGameCode={gameCodeInUrl} onJoined={handleJoined} />
      )}
    </div>
  );
}

type CurrentGameProps = {
  session: Session;
  onLeave: () => void;
};

function CurrentGame({ session, onLeave }: CurrentGameProps) {
  const connection = useGameState(session.gameCode);

  switch (connection.status) {
    case "connecting":
      return <p className="text-center text-slate-500">Connexion à la partie…</p>;
    case "not_found":
      return (
        <ConnectionProblem
          message="Cette partie n'existe plus. Le serveur a peut-être redémarré : les parties sont gardées en mémoire."
          actionLabel="Retour à l'accueil"
          onAction={onLeave}
        />
      );
    case "lost":
      return (
        <ConnectionProblem
          message="La connexion au serveur a été perdue."
          actionLabel="Se reconnecter"
          onAction={() => window.location.reload()}
        />
      );
    case "connected":
      if (connection.gameState.status === "waiting") {
        return <LobbyScreen gameState={connection.gameState} session={session} />;
      }
      return <GameScreen gameState={connection.gameState} session={session} />;
  }
}

type ConnectionProblemProps = {
  message: string;
  actionLabel: string;
  onAction: () => void;
};

function ConnectionProblem({ message, actionLabel, onAction }: ConnectionProblemProps) {
  return (
    <div className="mx-auto max-w-sm space-y-4 rounded-2xl bg-white p-6 text-center shadow-sm ring-1 ring-slate-200">
      <p role="alert">{message}</p>
      <button
        onClick={onAction}
        className="w-full rounded-lg bg-indigo-600 px-4 py-2 font-medium text-white hover:bg-indigo-700"
      >
        {actionLabel}
      </button>
    </div>
  );
}
