from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.db.base_class import Base

class User(Base):
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    
    layers = relationship("Layer", back_populates="owner", cascade="all, delete-orphan")
    styles = relationship("Style", back_populates="owner", cascade="all, delete-orphan")