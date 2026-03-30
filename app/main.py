from fastapi import FastAPI

from app.api.routes import router


# `app/main.py` is the runtime entrypoint.
# In production this file often stays intentionally small so startup wiring
# remains easy to reason about and safer to change.
app = FastAPI(
    title="Agentic RAG Starter",
    version="0.1.0",
    description="A teachable open-source Agentic RAG starter project.",
)

# Keeping route registration here gives us a clear boundary:
# FastAPI bootstraps the app, and the feature logic lives elsewhere.
app.include_router(router)
