from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from db.config import settings
from db.session import AsyncSessionLocal, engine, get_db
from db.storage import ensure_bucket_exists, get_s3_client
from routers.lesions import router as lesions_router
from routers.user_cases import router as user_cases_router
from routers.published_cases import router as published_cases_router
from routers.vocabularies import router as vocabularies_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with AsyncSessionLocal() as session:
        await session.execute(text("SELECT 1"))
    ensure_bucket_exists()
    yield
    await engine.dispose()


app = FastAPI(title="Lesion Trauma API", version="0.1.0", lifespan=lifespan)
app.include_router(user_cases_router, prefix="/api/v1")
app.include_router(published_cases_router, prefix="/api/v1")
app.include_router(lesions_router, prefix="/api/v1")
app.include_router(vocabularies_router, prefix="/api/v1")


@app.get("/health")
async def health(db: AsyncSession = Depends(get_db)):
    try:
        await db.execute(text("SELECT 1"))
        get_s3_client().head_bucket(Bucket=settings.s3_bucket)
    except Exception as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return {"status": "ok"}
