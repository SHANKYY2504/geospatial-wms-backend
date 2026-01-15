from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.core.config import settings
from app.db.session import get_db
from app.api.v1 import login,uploads,layers,search,styles

app = FastAPI(title=settings.PROJECT_NAME)

app.include_router(login.router,prefix=settings.API_V1_STR)
app.include_router(uploads.router, prefix=f"{settings.API_V1_STR}/me")
app.include_router(layers.router, prefix=f"{settings.API_V1_STR}/me")
app.include_router(search.router, prefix=f"{settings.API_V1_STR}/me")
app.include_router(styles.router, prefix=f"{settings.API_V1_STR}/me")

@app.get("/")
def read_root():
    return {"message": "GeoSpatial Backend is running"}

@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    try:
        
        db.execute(text("SELECT 1"))
        return {"status": "Database connection healthy"}
    except Exception as e:
        return {"status": "Database connection failed", "error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)