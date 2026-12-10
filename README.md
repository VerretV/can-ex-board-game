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
**Pour tester seul**, ouvre le lien dans un autre onglet : chaque onglet est un joueur différent.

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
