import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.core.config import settings
from backend.core.errors import catch_exceptions_middleware
from backend.core.logging import logger
from backend.database import Base, engine
from backend.services.scheduler import setup_scheduler, shutdown_scheduler
from backend.routers import (
    tasks_router, workspaces_router, habits_router, trackers_router, dashboard_router, settings_router, analytics_router, reviews_router, exports_router, focus_router
)

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Productivity & Task Management API",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Tauri will serve from localhost
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.middleware("http")(catch_exceptions_middleware)

app.include_router(dashboard_router)
app.include_router(workspaces_router)
app.include_router(tasks_router)
app.include_router(habits_router)
app.include_router(trackers_router)
app.include_router(settings_router)
app.include_router(analytics_router)
app.include_router(reviews_router)
app.include_router(exports_router)
app.include_router(focus_router)

@app.on_event("startup")
async def startup_event():
    logger.info(f"Starting {settings.app_name} backend...")
    Base.metadata.create_all(bind=engine)
    setup_scheduler()

@app.on_event("shutdown")
async def shutdown_event():
    logger.info(f"Shutting down {settings.app_name} backend...")
    shutdown_scheduler()

@app.get("/")
def root():
    return {"message": f"Welcome to {settings.app_name} API"}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
