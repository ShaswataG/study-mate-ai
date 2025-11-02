# app/main.py
from fastapi import FastAPI, Request
from app.routes import ingest, chat, analyze
from app.utils.errors import ServiceError
from fastapi.responses import JSONResponse
import logging

app = FastAPI(title="Personalized Education - FastAPI ML Service")

# include routers
app.include_router(ingest.router)
app.include_router(chat.router)
app.include_router(analyze.router)


@app.exception_handler(ServiceError)
async def service_error_handler(request: Request, exc: ServiceError):
    return JSONResponse(status_code=exc.status_code, content={"error": exc.detail})


@app.get("/health")
async def health():
    return {"status": "ok"}
