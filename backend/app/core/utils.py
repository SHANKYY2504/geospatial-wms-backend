import os
import shutil
import uuid
from pathlib import Path
from fastapi import UploadFile, HTTPException

STORAGE_ROOT = Path("storage")

def validate_file_extension(filename: str):
    allowed_extensions = {".tif", ".tiff", ".geojson", ".json"}
    ext = Path(filename).suffix.lower()
    if ext not in allowed_extensions:
        raise HTTPException(
            status_code=400, 
            detail=f"Unsupported file format: {ext}. Only GeoTIFF and GeoJSON are allowed."
        )
    return ext

def save_upload_file(upload_file: UploadFile, user_id: int) -> dict:

    upload_id = str(uuid.uuid4())
    
    upload_dir = STORAGE_ROOT / str(user_id) / "datasets" / upload_id
    upload_dir.mkdir(parents=True, exist_ok=True)
    
    file_path = upload_dir / upload_file.filename
    
    try:
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(upload_file.file, buffer)
    except Exception as e:
        shutil.rmtree(upload_dir)
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")
        
    return {
        "upload_id": upload_id,
        "file_path": str(file_path),
        "filename": upload_file.filename
    }