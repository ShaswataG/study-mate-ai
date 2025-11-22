# app/main.py
from fastapi import FastAPI, Request
from app.routes.internal import chat, analyze_note, content_item, note
from app.utils.errors import ServiceError
from fastapi.responses import JSONResponse
import logging

app = FastAPI(title="Personalized Education - FastAPI ML Service")

# include routers
app.include_router(content_item.router, prefix="/internal/content-item")
app.include_router(chat.router, prefix="/internal/chat")
app.include_router(analyze_note.router, prefix="/internal/analyze")
app.include_router(note.router, prefix="/internal/notes")

@app.exception_handler(ServiceError)
async def service_error_handler(request: Request, exc: ServiceError):
    return JSONResponse(status_code=exc.status_code, content={"error": exc.detail})


@app.get("/health")
async def health():
    return {"status": "ok"}
