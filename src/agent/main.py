"""Entrypoint for the Orchestrator agent.

Unlike the frozen worker entrypoint, the orchestrator is the human-facing entry
point of the system, so on top of the standard agent-core service it also serves
a small repo-URL UI at ``GET /`` (see :mod:`agent.ui`). The UI posts to the same
``/run`` endpoint the API uses, so there is one code path for both.
"""
from __future__ import annotations

import uvicorn
from agent_core.config import settings
from agent_core.service import create_app
from fastapi.responses import HTMLResponse

from .agent import build_agent
from .ui import INDEX_HTML


def build_app():
    """Build the FastAPI app: agent-core's routes, with ``/`` serving the repo-URL UI.

    agent-core serves a generic "test console" at ``/``; we drop that route and
    serve the orchestrator's repo-URL page there instead (health/metrics/run are
    left untouched).
    """
    app = create_app(build_agent())
    app.router.routes = [r for r in app.router.routes if getattr(r, "path", None) != "/"]

    @app.get("/", response_class=HTMLResponse, include_in_schema=False)
    def index() -> str:
        return INDEX_HTML

    return app


def main() -> None:
    uvicorn.run(build_app(), host=settings.host, port=settings.port)


if __name__ == "__main__":
    main()
