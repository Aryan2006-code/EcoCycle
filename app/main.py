from fastapi import FastAPI

app = FastAPI(
    title="EcoCycle API",
    description="Plastic Waste Collection and Recycling Marketplace",
    version ="1.0.0" 
)

@app.get("/")
async def root():
    return {'message': "Welcome to EcoCycle API" , 
            "version" : "1.0.0"}


@app.get("/health")
async def health():
    return {"status": "healthy"}