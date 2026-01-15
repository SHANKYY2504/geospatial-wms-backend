from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from typing import Optional
from sqlalchemy.orm import Session
from app.api import deps
from app.core import utils
from app.models.user import User
from app.models.layer import Layer
from app.services.geoserver import geoserver_service # Import the service

router = APIRouter()

@router.post("/uploads")
def upload_dataset(
    file: UploadFile = File(...),
    title: str = Form(...),
    tags: Optional[str] = Form(None),
    current_user: User = Depends(deps.get_current_user),
    db: Session = Depends(deps.get_db)
):
    # 1. Validate
    ext = utils.validate_file_extension(file.filename)
    
    # 2. Save Local
    file_info = utils.save_upload_file(file, current_user.id)
    
    # 3. Publish to GeoServer
    store_name = f"layer_{file_info['upload_id']}" # Unique store name
    
    try:
        if ext in [".tif", ".tiff"]:
            gs_metadata = geoserver_service.publish_geotiff(
                current_user.username, store_name, file_info["file_path"]
            )
            layer_type = "raster"
        elif ext in [".geojson", ".json"]:
            gs_metadata = geoserver_service.publish_geojson(
                current_user.username, store_name, file_info["file_path"]
            )
            layer_type = "vector"
            
    except Exception as e:
        # If GeoServer fails, you might want to delete the local file
        raise HTTPException(status_code=500, detail=f"GeoServer Error: {str(e)}")

    # [cite_start]4. Save Metadata to Database [cite: 70-77]
    new_layer = Layer(
        title=title,
        layer_type=layer_type,
        workspace=gs_metadata["workspace"],
        store_name=store_name,
        layer_name=gs_metadata["layer_name"],
        file_path=file_info["file_path"],
        owner_id=current_user.id,
        # For now, we insert a dummy bbox or you can parse it from the file
        bbox="POLYGON((0 0, 0 10, 10 10, 10 0, 0 0))" 
    )
    
    db.add(new_layer)
    db.commit()
    db.refresh(new_layer)

    return {
        "id": new_layer.id,
        "wms_url": gs_metadata["wms_url"],
        "layer_name": gs_metadata["qualified_name"],
        "status": "published"
    }