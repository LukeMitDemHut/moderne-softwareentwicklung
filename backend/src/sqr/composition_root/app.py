"""The composition root: the one place in the codebase that may import every context."""

from fastapi import FastAPI


def create_app() -> FastAPI:
    """Assembles the single application object that every adapter shares."""
    app = FastAPI()

    @app.get("/api/health")
    def health() -> dict[str, str]:
        """Answers, per probe, that this process is alive. Nothing more is promised."""
        return {"status": "ok"}

    return app
