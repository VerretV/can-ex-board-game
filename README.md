# Jeu de propriétés multijoueur

Jeu de plateau simplifié (inspiré du Monopoly) : 2 à 4 joueurs s'affrontent en temps réel, chacun depuis son navigateur.
Backend Python + FastAPI, frontend React + TypeScript.

## Lancer l'application

Prérequis : Python 3.13+ avec [uv](https://docs.astral.sh/uv/), Node 20+, et [just](https://github.com/casey/just) (`brew install just`).

```bash
just install   # installe les dépendances (une seule fois)
just dev       # lance le backend (port 8000) et le frontend (port 5173). Ctrl+C arrête les deux.
```

Ouvre http://localhost:5173, crée une partie, puis partage le lien ou le code.
Pour tester seul, ouvre le lien dans un autre onglet : chaque onglet est un joueur différent.

Autres commandes : `just test` (tests du backend), `just check` (tests + lint + build).
Sans `just`, chaque commande du `justfile` peut être lancée à la main.

## Architecture

```
backend/app/
  game/                  Règles du jeu, en Python pur (aucune dépendance à FastAPI)
    rules.py             Constantes : argent de départ, salaire, nombre de joueurs
    board.py             Le plateau fixe de 16 cases
    game.py              Game et Player : lobby, tours, achat, loyer, faillite, gagnant
  api/                   Couche web
    routes.py            Routes REST (actions) + WebSocket (diffusion de l'état)
    dto.py               Formats échangés avec le frontend, conversion Game -> GameState
    game_store.py        Parties et jetons des joueurs, en mémoire
    connections.py       WebSockets ouverts par partie
  main.py                Création de l'app, CORS, erreurs de règles -> HTTP 400
backend/tests/           Tests des règles, de l'API et de la diffusion WebSocket

frontend/src/
  api.ts                 Toutes les requêtes HTTP vers le backend
  useGameState.ts        Connexion WebSocket : état de la connexion et dernier état reçu
  useAction.ts           Requête lancée par un bouton : en cours (anti double-clic) et erreur
  session.ts             Identité du joueur (sessionStorage) et code de partie dans l'URL
  types.ts               Types miroirs de backend/app/api/dto.py
  App.tsx                Choisit l'écran : accueil, lobby ou partie
  components/            HomeScreen, LobbyScreen, GameScreen, Board, PlayerList, EventLog
```

## Choix techniques

- Les règles du jeu (`backend/app/game/`) sont en Python pur, sans FastAPI. Je voulais pouvoir les tester sans serveur. Le dé est passé en paramètre à `play_turn` pour que les tests soient déterministes.
- Les actions passent par des POST. Après chaque action, le serveur envoie l'état complet de la partie à tout le monde par WebSocket. C'est plus simple que d'envoyer des diffs, et l'état est petit.
- Le serveur décide de tout, le frontend ne fait qu'afficher l'état et envoyer des actions.
- Chaque joueur reçoit un token secret quand il rejoint (gardé dans le `sessionStorage`). Il n'est jamais dans l'état diffusé, donc personne ne peut jouer à la place d'un autre.
- Une règle non respectée lève une `GameError`, convertie en 400 dans `main.py`. Ce qui serait un bug (un dé invalide, par exemple) lève une `ValueError`.
- Tout est en mémoire. Pas besoin de lock : tout roule dans une seule event loop, et les règles s'appliquent sans `await` au milieu.

## Règles

Là où l'énoncé laissait de la place, j'ai tranché comme suit :

- un seul dé à 6 faces, et un plateau de 16 cases (le départ, 11 propriétés, 4 cases vides)
- l'achat est automatique, comme dans l'énoncé
- si le joueur n'a pas assez d'argent pour acheter, il ne se passe rien
- salaire de 50 $ quand on passe ou qu'on arrive sur le départ
- en faillite, le joueur donne ce qui lui reste au propriétaire, et ses propriétés redeviennent libres
- seul le créateur peut lancer la partie (2 à 4 joueurs), et personne ne peut rejoindre ensuite
- les tours suivent l'ordre d'arrivée

Pour les montants : 1000 $ au départ, 50 $ de salaire et un loyer égal au prix. Avec des loyers plus bas, le salaire compensait et les parties ne finissaient jamais.

## Limites

- Si un joueur quitte, la partie reste bloquée sur son tour.
- Redémarrer le serveur efface les parties.
- Dupliquer un onglet donne deux onglets pour le même joueur.
- Pas de tests frontend.

## Avec plus de temps

1. Gérer les joueurs qui partent, avec un délai par tour. C'est le seul cas où une partie devient injouable.
2. Reconnecter le WebSocket automatiquement après une coupure, au lieu du bouton qui recharge la page.
3. Déplacer le texte affiché vers le frontend. Aujourd'hui, le backend produit les phrases du journal en français (« Alice achète… »). Il enverrait plutôt des événements structurés (`{"type": "bought", "player_id": ..., "square": ...}`) que le frontend mettrait en forme, ce qui permettrait aussi de traduire l'interface.
4. Une limite de tours pour que les parties à 4 se terminent.
5. Générer les types TypeScript à partir de l'OpenAPI.
6. Sauvegarder les parties (dans Redis ou une base de données), seulement quand on en aura besoin, par exemple pour qu'elles survivent à un redémarrage du serveur.
