import os
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database.init_db import init_db
from routes.products import router as products_router
from routes.analyze import router as analyze_router
from routes.export import router as export_router

# Load environment variables from .env if present
load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure database tables exist at server startup
    init_db()
    yield


app = FastAPI(title="Prodexa Backend", lifespan=lifespan)


# Configure CORS
cors_origins_env = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
origins = [origin.strip() for origin in cors_origins_env.split(",") if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(products_router)
app.include_router(analyze_router)
app.include_router(export_router)


@app.get("/")
def read_root():
    return {"status": "ok"}
