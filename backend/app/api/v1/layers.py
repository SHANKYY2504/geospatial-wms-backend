import os
import shutil
from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.orm import Session

from app.api import deps
from app.core import utils
from app.models.user import User
from app.models.layer import Layer
from app.services.geoserver import geoserver_service

router = APIRouter()

@router.get("/layers", response_model=None)
def list_my_layers(
    current_user: User = Depends(deps.get_current_user),
    db: Session = Depends(deps.get_db)
) -> Any:
    """
    List all layers owned by the authenticated user[cite: 90].
    """
    layers = db.query(Layer).filter(Layer.owner_id == current_user.id).all()
    

    return [
        {
            "id": l.id,
            "title": l.title,
            "type": l.layer_type,
            "wms_url": f"{geoserver_service.base_url}/{l.workspace}/wms",
            "layer_name": l.layer_name,
            "created_at": l.created_at
        }
        for l in layers
    ]

@router.delete("/layers/{layer_id}")
def delete_layer(
    layer_id: int = Path(..., title="The ID of the layer to delete"),
    current_user: User = Depends(deps.get_current_user),
    db: Session = Depends(deps.get_db)
):
    """
    Delete a layer physically, from GeoServer, and from DB [cite: 100-105].
    """
    
    layer = db.query(Layer).filter(Layer.id == layer_id).first()
    if not layer:
        raise HTTPException(status_code=404, detail="Layer not found")
        
    if layer.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this layer")

    
    try:
        geoserver_service.delete_layer(
            workspace=layer.workspace,
            store_name=layer.store_name,
            layer_name=layer.layer_name
        )
    except Exception as e:
        print(f"Warning: GeoServer cleanup failed: {e}")
       
    try:
        file_dir = os.path.dirname(layer.file_path)
        if os.path.exists(file_dir):
            shutil.rmtree(file_dir)
    except Exception as e:
        print(f"Warning: File deletion failed: {e}")

   
    db.delete(layer)
    db.commit()

    return {"status": "success", "message": "Layer deleted successfully"}