from sqlalchemy import Column, Integer, String
from database import Base  

class Users(Base):
    __tablename__ = "users"  # table name in SQLite
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
