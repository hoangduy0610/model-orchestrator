"""
Shared database models
"""
from datetime import datetime
from sqlalchemy import create_engine, Column, String, DateTime, Text, Integer
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
import json

Base = declarative_base()


class ProcessingJob(Base):
    """Model for image processing jobs"""
    __tablename__ = 'processing_jobs'
    
    job_id = Column(String(36), primary_key=True)
    model_type = Column(String(50), nullable=False, index=True)
    status = Column(String(20), nullable=False, default='queued', index=True)
    # Status values: queued, processing, completed, failed
    
    image_path = Column(String(500), nullable=False)
    result = Column(Text, nullable=True)  # JSON string
    error_message = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    
    worker_name = Column(String(100), nullable=True)
    retry_count = Column(Integer, default=0)
    
    def to_dict(self):
        """Convert model to dictionary"""
        result_data = None
        if self.result:
            try:
                result_data = json.loads(self.result)
            except:
                result_data = self.result
        
        return {
            'job_id': self.job_id,
            'model_type': self.model_type,
            'status': self.status,
            'image_path': self.image_path,
            'result': result_data,
            'error_message': self.error_message,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'worker_name': self.worker_name,
            'retry_count': self.retry_count
        }


def get_db_engine():
    """Get database engine"""
    database_url = os.getenv('DATABASE_URL', 'postgresql://postgres:postgres123@localhost:5432/model_orchestrator')
    return create_engine(database_url)


def get_db_session():
    """Get database session"""
    engine = get_db_engine()
    Session = sessionmaker(bind=engine)
    return Session()


def init_db():
    """Initialize database tables"""
    engine = get_db_engine()
    Base.metadata.create_all(engine)
    print("Database tables created successfully!")


if __name__ == '__main__':
    init_db()
