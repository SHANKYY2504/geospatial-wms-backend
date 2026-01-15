from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, Path, Body
from sqlalchemy.orm import Session
from app.api import deps
from app.core import utils
from app.models.user import User
from app.models.layer import Layer
from app.models.style import Style
from app.services.geoserver import geoserver_service

router = APIRouter()

@router.post("/styles")
def upload_style(
    file: UploadFile = File(...),
    name: str = Form(...),
    current_user: User = Depends(deps.get_current_user),
    db: Session = Depends(deps.get_db)
):
   
    file_info = utils.save_upload_file(file, current_user.id)
    
    
    ws_name = geoserver_service.create_workspace(current_user.username)
    
    try:
        geoserver_service.publish_style(ws_name, name, file_info["file_path"])
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"GeoServer Error: {str(e)}")

    new_style = Style(
        name=name,
        file_path=file_info["file_path"],
        owner_id=current_user.id
    )
    db.add(new_style)
    db.commit()
    
    return {"status": "success", "style_id": new_style.id}

@router.put("/layers/{layer_id}/style")
def apply_style(
    layer_id: int,
    style_id: int = Body(..., embed=True), 
    current_user: User = Depends(deps.get_current_user),
    db: Session = Depends(deps.get_db)
):
    
    layer = db.query(Layer).filter(Layer.id == layer_id, Layer.owner_id == current_user.id).first()
    style = db.query(Style).filter(Style.id == style_id, Style.owner_id == current_user.id).first()
    
    if not layer or not style:
        raise HTTPException(status_code=404, detail="Layer or Style not found")

   
    try:
        geoserver_service.apply_style_to_layer(layer.workspace, layer.layer_name, style.name)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"GeoServer Error: {str(e)}")
        
    return {"status": "success", "message": f"Style {style.name} applied to {layer.title}"}