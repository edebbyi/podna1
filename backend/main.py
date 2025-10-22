from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.core.config import settings
import importlib
import sys

app = FastAPI(
    title="Podna API",
    description="AI-powered fashion design partner",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes (import lazily so missing optional deps don't crash startup)
def include_optional(module_path: str, prefix: str, tags: list[str]) -> None:
    try:
        module = importlib.import_module(module_path)
        router = getattr(module, "router")
        app.include_router(router, prefix=prefix, tags=tags)
    except Exception as e:
        print(f"[startup] Skipping {module_path}: {e}", file=sys.stderr)

include_optional("backend.api.auth", "/api/auth", ["auth"])
include_optional("backend.api.upload", "/api/upload", ["upload"])
include_optional("backend.api.portfolio", "/api/portfolio", ["portfolio"])
include_optional("backend.api.generation", "/api/generation", ["generation"])
include_optional("backend.api.feedback", "/api/feedback", ["feedback"])
include_optional("backend.api.profile", "/api/profile", ["profile"])
include_optional("backend.api.voice", "/api/voice", ["voice"])
include_optional("backend.api.onboarding", "/api/onboarding", ["onboarding"])

@app.get("/")
async def root():
    return {"message": "Podna API", "version": "1.0.0", "status": "running"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
