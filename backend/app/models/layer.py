from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Float
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from geoalchemy2 import Geometry  
from app.db.base_class import Base

class Layer(Base):
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    
    
    layer_type = Column(String, nullable=False) 
    
   
    workspace = Column(String, nullable=False)
    store_name = Column(String, nullable=False)
    layer_name = Column(String, nullable=False) 
    
    
    bbox = Column(Geometry('POLYGON', srid=4326)) 
    
    file_path = Column(String, nullable=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    owner_id = Column(Integer, ForeignKey("user.id"), nullable=False)
    owner = relationship("User", back_populates="layers")