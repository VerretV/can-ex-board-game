// The session is kept in sessionStorage: it survives a page refresh, and each
// browser tab has its own, so you can play several players from one browser.
import type { Session } from "./types";

function storageKey(gameCode: string): string {
  return `session-${gameCode}`;
}

export function saveSession(session: Session): void {
  sessionStorage.setItem(storageKey(session.gameCode), JSON.stringify(session));
}

export function loadSession(gameCode: string): Session | null {
  const saved = sessionStorage.getItem(storageKey(gameCode));
  return saved ? JSON.parse(saved) : null;
}

export function clearSession(gameCode: string): void {
  sessionStorage.removeItem(storageKey(gameCode));
}

export function readGameCodeFromUrl(): string | null {
  return new URLSearchParams(window.location.search).get("game");
}

export function writeGameCodeToUrl(gameCode: string): void {
  window.history.pushState(null, "", `?game=${gameCode}`);
}

export function clearGameCodeFromUrl(): void {
  window.history.pushState(null, "", "/");
}

export function shareLink(gameCode: string): string {
  return `${window.location.origin}/?game=${gameCode}`;
}
