import { useState } from "react";

/**
 * Runs a request triggered by the user (a button click) and tracks it:
 * - `isPending` is true while the request runs, to disable the button and prevent double clicks
 *   (e.g. a double click on "Créer une partie" would otherwise create two games);
 * - `errorMessage` holds the error of the last request, to show it under the button.
 */
export function useAction() {
  const [isPending, setIsPending] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  async function run(action: () => Promise<void>) {
    setIsPending(true);
    setErrorMessage(null);
    try {
      await action();
    } catch (error) {
      setErrorMessage(error instanceof Error ? error.message : "Erreur inattendue.");
    } finally {
      setIsPending(false);
    }
  }

  return { run, isPending, errorMessage };
}
