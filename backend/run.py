import uvicorn

from app.config import settings

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.nexus_host,
        port=settings.nexus_port,
        reload=False,
    )
