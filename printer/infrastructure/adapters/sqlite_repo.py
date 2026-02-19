from typing import List
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, DateTime, JSON
from sqlalchemy.orm import sessionmaker, declarative_base
from ...domain.entities import LabelJob
from ...domain.ports import JobRepositoryPort

Base = declarative_base()

class PrintJobModel(Base):
    __tablename__ = 'print_jobs'

    id = Column(String, primary_key=True)
    text_lines = Column(JSON)
    status = Column(String)
    output_path = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    def to_entity(self) -> LabelJob:
        return LabelJob(
            id=self.id,
            text_lines=self.text_lines,
            status=self.status,
            output_path=self.output_path,
            created_at=self.created_at
        )

class SqliteJobRepository(JobRepositoryPort):
    def __init__(self, db_path: str = None):
        if db_path is None:
            import os
            db_path = os.environ.get("LABEL_STATION_DB_PATH", "sqlite:///label_station.db")
        
        self.engine = create_engine(db_path, connect_args={"check_same_thread": False})
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)

    def save(self, job: LabelJob) -> LabelJob:
        session = self.Session()
        model = PrintJobModel(
            id=job.id,
            text_lines=job.text_lines,
            status=job.status,
            output_path=job.output_path,
            created_at=job.created_at or datetime.utcnow()
        )
        session.add(model)
        session.commit()
        session.refresh(model)
        entity = model.to_entity()
        session.close()
        return entity

    def get_all(self, limit: int = 50, offset: int = 0) -> List[LabelJob]:
        session = self.Session()
        models = session.query(PrintJobModel).order_by(PrintJobModel.created_at.desc()).limit(limit).offset(offset).all()
        entities = [m.to_entity() for m in models]
        session.close()
        return entities
