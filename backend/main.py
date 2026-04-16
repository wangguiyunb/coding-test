"""
FastAPI application entry point for the coding test backend.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import init_db
from routers import (
    user_router,
    question_router,
    answer_router,
    leaderboard_router,
    pk_router
)
from routers.pk import pk_websocket_handler

# Create FastAPI application
app = FastAPI(
    title="程序员面试答题小游戏 API",
    description="Backend API for the programmer interview quiz game",
    version="1.0.0"
)

# Configure CORS middleware for H5 frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development; restrict in production
    allow_credentials=True,
    allow_methods=["*"],  # Allow all methods (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],  # Allow all headers
)

# Include routers
app.include_router(user_router, prefix="/api/user", tags=["user"])
app.include_router(question_router, prefix="/api/questions", tags=["questions"])
app.include_router(answer_router, prefix="/api/answer", tags=["answer"])
app.include_router(leaderboard_router, prefix="/api/leaderboard", tags=["leaderboard"])
app.include_router(pk_router, prefix="/api/pk", tags=["pk"])

# WebSocket route for PK battles
app.add_api_websocket_route("/ws/pk/{room_id}", pk_websocket_handler)


@app.on_event("startup")
async def startup_event():
    """
    Initialize database on application startup.
    """
    init_db()


@app.get("/")
def root():
    """
    Root endpoint returning API information.
    """
    return {
        "message": "程序员面试答题小游戏 API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "user": "/api/user/login, /api/user/stats/{user_id}",
            "questions": "/api/questions",
            "answer": "/api/answer",
            "leaderboard": "/api/leaderboard",
            "pk": "/api/pk/start, /api/pk/finish"
        }
    }


@app.get("/health")
def health_check():
    """
    Health check endpoint.
    """
    return {"status": "healthy", "message": "API is running"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)