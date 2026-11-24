"""Health check endpoint"""


from fastapi import APIRouter

router = APIRouter()


@router.get("/health", tags=["Health"])
async def health_check():
    return {
        "status": "healthy",
        "message": "Agent Development Lab API is running"
    }
