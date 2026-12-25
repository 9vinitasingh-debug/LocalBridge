from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./models.db")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Model(Base):
    __tablename__ = "models"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    repo_id = Column(String, nullable=True)  # HF repo id
    source = Column(String)  # hf, url, custom
    download_url = Column(Text)
    local_path = Column(Text, nullable=True)
    model_type = Column(String)  # llm, diffusion
    supports_image = Column(Boolean, default=False)
    size_bytes = Column(Integer, default=0)
    status = Column(String, default="pending")  # pending, downloading, ready, error
    progress = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

