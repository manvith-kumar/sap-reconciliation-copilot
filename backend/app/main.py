from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database.database import init_database
from app.routes.chat import router as chat_router


# ------------------------------------------------------------
# Create FastAPI application
# ------------------------------------------------------------

app = FastAPI(
    title="SAP Reconciliation Copilot",
    description=(
        "AI-powered SAP-style data reconciliation "
        "chatbot using natural-language queries."
    ),
    version="1.0.0",
)


# ------------------------------------------------------------
# CORS CONFIGURATION
# ------------------------------------------------------------
# Allows the React frontend running on Vite
# (localhost:5173 / 127.0.0.1:5173) to communicate
# with this FastAPI backend.
# ------------------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ------------------------------------------------------------
# Initialize database
# ------------------------------------------------------------

init_database()


# ------------------------------------------------------------
# Register routes
# ------------------------------------------------------------

app.include_router(
    chat_router
)


# ------------------------------------------------------------
# Root endpoint
# ------------------------------------------------------------

@app.get("/")
def root():

    return {
        "application": "SAP Reconciliation Copilot",
        "status": "running",
        "message": (
            "SAP Reconciliation Copilot API is running."
        ),
    }


# ------------------------------------------------------------
# Health check
# ------------------------------------------------------------

@app.get("/health")
def health():

    return {
        "status": "healthy"
    }