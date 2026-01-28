from fastapi import FastAPI

app = FastAPI(
    title="Digital Marketing Data Platform API",
    description="API for accessing centralized marketing data from Google Ads, Facebook Ads, and more.",
    version="1.0.0"
)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Digital Marketing Data Platform API"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}
