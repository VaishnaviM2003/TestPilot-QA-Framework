"""FastAPI entrypoint.

Demonstrates:
- Modules & packages
- Executing as a script (uvicorn)
- Docstrings & typing
"""
from __future__ import annotations
from fastapi import FastAPI
from loguru import logger
from .routers import auth, customers, products, orders, metrics

app = FastAPI(title="Capstone Backend (FastAPI + MySQL + Agents)")

@app.get("/health")
def health() -> dict:
    """Simple health endpoint."""
    return {"status": "ok"}

app.include_router(auth.router)
app.include_router(customers.router)
app.include_router(products.router)
app.include_router(orders.router)
app.include_router(metrics.router)

if __name__ == "__main__":
    # Executing module as a script (Python fundamentals)
    import uvicorn
    logger.info("Starting FastAPI with Uvicorn...")
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
