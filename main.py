from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from fastapi.staticfiles import StaticFiles

from services.disease_service import (
    get_global_stats,
    get_country_stats,
    get_all_countries
)

from services.alerts_service import get_outbreak_alerts
from utils.data_processor import normalize_country_data


# Tag groups for documentation
tags_metadata = [
    {
        "name": "System",
        "description": "System status and API health checks"
    },
    {
        "name": "Disease Statistics",
        "description": "Global and country-level disease statistics"
    },
    {
        "name": "Outbreak Monitoring",
        "description": "Latest outbreak alerts"
    },
    {
        "name": "Analytics",
        "description": "Data for visualization and heatmaps"
    }
]


# Create FastAPI app
app = FastAPI(
    title="MedFusion Disease Surveillance API",
    description="""
Backend API powering a real-time disease surveillance dashboard.

### Features
• Global disease statistics  
• Country-level monitoring  
• Real-time outbreak alerts  
• Heatmap analytics for visualization
""",
    version="1.0.0",
    openapi_tags=tags_metadata,
    docs_url="/docs",
    redoc_url="/redoc"
)


# Serve static files (logo)
app.mount("/static", StaticFiles(directory="static"), name="static")


# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Custom OpenAPI to include logo
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title="MedFusion Disease Surveillance API",
        version="1.0.0",
        description="Backend API powering the MedFusion disease surveillance dashboard.",
        routes=app.routes,
    )

    openapi_schema["info"]["x-logo"] = {
        "url": "/static/logo.png"
    }

    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi


# ---------------- SYSTEM ---------------- #

@app.get("/", tags=["System"], summary="API Home")
def home():
    return {"message": "MedFusion Disease Surveillance Backend Running"}


@app.get("/health", tags=["System"], summary="Health Check")
def health():
    return {"status": "running", "service": "MedFusion API"}


@app.get("/about", tags=["System"], summary="About the API")
def about():
    return {
        "project": "MedFusion Disease Surveillance Dashboard",
        "purpose": "Monitor global disease trends and outbreak alerts"
    }


# ---------------- DISEASE STATISTICS ---------------- #

@app.get("/global", tags=["Disease Statistics"], summary="Get global disease statistics")
def global_stats():
    return get_global_stats()


@app.get("/countries", tags=["Disease Statistics"], summary="Get statistics for all countries")
def countries():
    return get_all_countries()


@app.get("/country/{name}", tags=["Disease Statistics"], summary="Get statistics for a specific country")
def country(name: str):
    data = get_country_stats(name)
    return normalize_country_data(data)


# ---------------- ALERTS ---------------- #

@app.get("/alerts", tags=["Outbreak Monitoring"], summary="Get outbreak alerts")
def alerts():
    return get_outbreak_alerts()


# ---------------- ANALYTICS ---------------- #

@app.get("/heatmap", tags=["Analytics"], summary="Get heatmap data")
def heatmap():

    countries = get_all_countries()

    results = []

    for c in countries:
        results.append({
            "country": c["country"],
            "cases": c["cases"],
            "lat": c["countryInfo"]["lat"],
            "long": c["countryInfo"]["long"]
        })

    return results
