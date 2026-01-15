from typing import Optional, List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, func
from geoalchemy2.elements import WKTElement
from geoalchemy2.functions import ST_Intersects, ST_MakeEnvelope, ST_DWithin, ST_GeomFromText, ST_Centroid, ST_X, ST_Y

from app.api import deps
from app.models.user import User
from app.models.layer import Layer
from app.services.geoserver import geoserver_service

router = APIRouter()

@router.get("/search")
def search_layers(
    q: Optional[str] = Query(None, description="Keyword search (title/tags)"),
    bbox: Optional[str] = Query(None, description="minLon,minLat,maxLon,maxLat"),
    near: Optional[str] = Query(None, description="lat,lon,radius_km"),
    layer_type: Optional[str] = Query(None, alias="type", description="raster or vector"),
    current_user: User = Depends(deps.get_current_user),
    db: Session = Depends(deps.get_db)
):
    """
    Unified Search API tailored for Cesium[cite: 107].
    """
    
    query = db.query(Layer).filter(Layer.owner_id == current_user.id)

  
    if q:
        search_term = f"%{q}%"
        query = query.filter(
            or_(
                Layer.title.ilike(search_term),
                Layer.layer_name.ilike(search_term)
              
            )
        )

 
    if layer_type:
        query = query.filter(Layer.layer_type == layer_type)

    if bbox:
        try:
            min_x, min_y, max_x, max_y = map(float, bbox.split(","))
           
            envelope = ST_MakeEnvelope(min_x, min_y, max_x, max_y, 4326)
           
            query = query.filter(ST_Intersects(Layer.bbox, envelope))
        except ValueError:
            pass 

  
    if near:
        try:
            lat, lon, radius_km = map(float, near.split(","))
            point = ST_GeomFromText(f'POINT({lon} {lat})', 4326)
            
            radius_deg = radius_km / 111.0 
            query = query.filter(ST_DWithin(Layer.bbox, point, radius_deg))
        except ValueError:
            pass

    results = query.all()
    
    
    response = []
    for layer in results:

        response.append({
            "id": layer.id,
            "title": layer.title,
            "type": layer.layer_type,
            "wms_url": f"{geoserver_service.base_url}/{layer.workspace}/wms",
            "layer_name": layer.layer_name,
            "qualified_name": f"{layer.workspace}:{layer.layer_name}",
           
        })
        
    return response