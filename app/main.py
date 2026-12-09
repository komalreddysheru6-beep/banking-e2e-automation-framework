from pathlib import Path
from fastapi.staticfiles import StaticFiles
from app.routers import web

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import init_db
from app.routers import auth, accounts, transactions


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="RDR2 Bank Digital Banking API",
    description="Personal Banking E2E Automation Project",
    version="1.0.0",
    lifespan=lifespan
)


app.include_router(auth.router)
app.include_router(accounts.router)
app.include_router(transactions.router)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "RDR2 Bank",
        "version": "1.0.0"
    }


# Frontend static resources
app.mount(
    "/static",
    StaticFiles(
        directory=str(
            Path(__file__).resolve().parent / "static"
        )
    ),
    name="static"
)

# Frontend web pages
app.include_router(web.router)
