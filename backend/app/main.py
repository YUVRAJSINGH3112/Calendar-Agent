from fastapi import FastAPI
from app.routes.chat import router as chat_router
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(
    title="Calendar Agent API",
    description="AI-powered calendar management assistant",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(
    chat_router,
    prefix="/api/v1",
    tags=["Chat"]
)


@app.get("/health", tags=["Health"])
def health():

    return {
        "status": "healthy",
        "service": "calendar-agent"
    }