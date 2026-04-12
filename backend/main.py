from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from database import connect_db, close_db
from routes import auth, upload, process, predict, dashboard, assistant, candidate_operations


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_db()
    yield
    await close_db()


app = FastAPI(
    title="Explainable Interview Rejection System API",
    description="AI-powered interview evaluation with SHAP explainability",
    version="1.0.0",
    lifespan=lifespan,
)

# ── CORS ──────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://*.vercel.app",   # covers all Vercel preview + production URLs
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Register Routers ───────────────────────────────────────────────────────────
app.include_router(auth.router)
app.include_router(upload.router)
app.include_router(process.router)
app.include_router(predict.router)
app.include_router(dashboard.router)
app.include_router(assistant.router)
app.include_router(candidate_operations.router)


@app.get("/")
async def root():
    return {"message": "Explainable Interview Rejection System API", "docs": "/docs"}


@app.get("/health")
async def health():
    return {"status": "ok"}
