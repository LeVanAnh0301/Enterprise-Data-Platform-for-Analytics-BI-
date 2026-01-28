from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from app.api.routers import performance

tags_metadata = [
    {
        "name": "Performance",
        "description": "Operations related to marketing performance metrics (Spend, ROAS, CPC, etc).",
    },
    {
        "name": "General",
        "description": "Health checks and general info.",
    },
]

app = FastAPI(
    title="Digital Marketing Data Platform API",
    description="""
    # Centralized Digital Marketing Data Platform
    
    This API provides access to unified marketing data from multiple sources including:
    *   **Facebook Ads**
    *   **Google Ads**
    
    ## Key Features
    *   **Unified Reporting**: Compare apples-to-apples performance.
    *   **Granular Drill-downs**: Analyze by Campaign, Ad, or Platform.
    """,
    version="1.0.0",
    contact={
        "name": "Data Engineering Team",
        "email": "data@example.com",
    },
    openapi_tags=tags_metadata,
    docs_url="/docs", # Custom URL for Swagger UI (Default is /docs)
    redoc_url="/redoc" # Custom URL for ReDoc (Default is /redoc)
)

# Register Routers
app.include_router(performance.router, prefix="/api/v1/performance", tags=["Performance"])

@app.get("/", include_in_schema=False)
def read_root():
    """Redirect to Swagger UI"""
    return RedirectResponse(url="/docs")

@app.get("/health", tags=["General"])
def health_check():
    """Health check endpoint to verify API status."""
    return {"status": "healthy"}
