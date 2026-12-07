from fastapi import FastAPI,HTTPException
from contextlib import asynccontextmanager

from pymongo.errors import PyMongoError

from .database import check_connection , client


@asynccontextmanager
async def lifespan(app:FastAPI):
    try:
        await check_connection()
        yield
    finally:
        await client.close()

app = FastAPI(
    title="EcoCycle API",
    description="Plastic Waste Collection and Recycling Marketplace",
    version ="1.0.0",
    lifespan = lifespan 

)

@app.get("/")
async def root():
    return {'message': "Welcome to EcoCycle API" , 
            "version" : "1.0.0"}


@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.get("/health/db")

async def database_health():
    try:
        await check_connection()

        return {
            "status": "healthy",
            "database": "MongoDB",
            "connection": "connected"
        }

    except PyMongoError:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )