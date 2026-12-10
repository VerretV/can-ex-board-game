from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import routes
from app.game.game import GameError

FRONTEND_URL = "http://localhost:5173"

app = FastAPI(title="Board Game API")

# Allow the React dev server to call this API from the browser.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_URL],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

app.include_router(routes.router)


@app.exception_handler(GameError)
def handle_game_error(request: Request, error: GameError) -> JSONResponse:
    """A broken game rule (e.g. playing out of turn) becomes an HTTP 400."""
    return JSONResponse(status_code=400, content={"detail": str(error)})


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
