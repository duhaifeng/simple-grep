"""FastAPI application entry point."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api import search, data, config, eval

app = FastAPI(
    title="Simple Grep – Lexical Retrieval API",
    version="0.1.0",
    description="Stage A lexical retrieval for chat evidence recall.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
    ],
    # Dev convenience: Vite may auto-pick a different port (e.g. 5174) if 5173 is taken.
    # Keep this constrained to loopback only.
    allow_origin_regex=r"^http://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(search.router)
app.include_router(data.router)
app.include_router(config.router)
app.include_router(eval.router)


@app.get("/api/health")
async def health():
    return {"status": "ok"}
