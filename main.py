"""
main file
"""
import logging

import uvicorn
from fastapi import FastAPI
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi_sqlalchemy import DBSessionMiddleware
from starlette.middleware.cors import CORSMiddleware

from api.v1.urls import router as api_router_v1
from api.v1.views.pages import router as pages_router
from core.models.models import Base
from core.utils.clients import DATABASE_URL, ENV, engine

logger = logging.getLogger()

app = FastAPI(
    title="Nested Fields Manager",
    description="Manage field definitions with unlimited nesting depth.",
    version="1.0.0",
)

# ── Middleware ────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(DBSessionMiddleware, db_url=DATABASE_URL)

# ── Static files ──────────────────────────────────────────────────────────────
app.mount("/static", StaticFiles(directory="static"), name="static")


# ── Exception handlers ────────────────────────────────────────────────────────
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    return JSONResponse(
        content=jsonable_encoder({"detail": exc.errors()[0]["msg"]}),
        status_code=400,
    )


# ── Startup ───────────────────────────────────────────────────────────────────
@app.on_event("startup")
async def startup_event():
    logger.info(f"Starting Nested Fields Manager | ENV={ENV}")
    Base.metadata.create_all(bind=engine)


# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(pages_router)
app.include_router(api_router_v1, prefix="/api/v1")


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
