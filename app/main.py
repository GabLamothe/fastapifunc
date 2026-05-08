from fastapi import FastAPI

from app.routers import llm

app = FastAPI(
    title="Mon API LLM",
    version="0.1.0",
    description="API FastAPI hébergée sur Azure Functions",
)

app.include_router(llm.router)


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/login")
async def login() -> dict[int, int]:
    return {1: 1}
