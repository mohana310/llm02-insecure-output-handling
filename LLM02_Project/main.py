
from fastapi import FastAPI
from vuln_endpoint import router as vuln_router

# Initialize the FastAPI application
app = FastAPI(
    title="LLM02 Security Lab",
    description="A vulnerable app to test Insecure Output Handling (XSS).",
    version="1.0.0"
)

# Register the vulnerable router
app.include_router(vuln_router)

@app.get("/")
def health_check():
    """Simple health check endpoint."""
    return {"status": "active", "message": "Navigate to /docs for Swagger UI"}
