from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from ...domain.entities import PrinterSettings
from ...domain.ports import SettingsRepositoryPort
from .sqlite_repo import Base, SqliteJobRepository
import os

class SettingsModel(Base):
    __tablename__ = 'settings'

    id = Column(Integer, primary_key=True)
    printer_identifier = Column(String)
    printer_model = Column(String)
    label_name = Column(String)
    red_mode = Column(Boolean)
    updated_at = Column(DateTime, default=datetime.utcnow)

    def to_entity(self) -> PrinterSettings:
        return PrinterSettings(
            id=self.id,
            printer_identifier=self.printer_identifier,
            printer_model=self.printer_model,
            label_name=self.label_name,
            red_mode=self.red_mode,
            updated_at=self.updated_at
        )

class SqliteSettingsRepository(SettingsRepositoryPort):
    def __init__(self, db_repo: SqliteJobRepository):
        self.db_repo = db_repo
        # Ensure table exists (create_all in SqliteJobRepository might have run before this model was imported, 
        # but since we share Base, we need to ensure this table is created.)
        # Actually, since SqliteSettingsRepository is initialized after SqliteJobRepository in dependencies,
        # and they share the same Base and engine, we might need to explicitly create this table if it wasn't picked up.
        # Best practice: Ensure all models are imported before Base.metadata.create_all(engine) is called.
        # However, for simplicity here, we can call create_all again for this table.
        SettingsModel.__table__.create(self.db_repo.engine, checkfirst=True)

    def get_settings(self) -> PrinterSettings:
        session = self.db_repo.Session()
        model = session.query(SettingsModel).filter_by(id=1).first()
        
        if not model:
            # Initialize with defaults or env vars
            model = SettingsModel(
                id=1,
                printer_identifier=os.environ.get('BROTHER_PRINTER_IDENTIFIER', 'usb://0x04f9:0x209b'),
                printer_model=os.environ.get('BROTHER_PRINTER_MODEL', 'QL-800'),
                label_name=os.environ.get('BROTHER_LABEL_NAME', '62'),
                red_mode=os.environ.get('BROTHER_PRINTER_RED', 'True').lower() == 'true',
                updated_at=datetime.utcnow()
            )
            session.add(model)
            session.commit()
            session.refresh(model)
        
        entity = model.to_entity()
        session.close()
        return entity

    def save_settings(self, settings: PrinterSettings) -> PrinterSettings:
        session = self.db_repo.Session()
        model = session.query(SettingsModel).filter_by(id=1).first()
        
        if model:
            model.printer_identifier = settings.printer_identifier
            model.printer_model = settings.printer_model
            model.label_name = settings.label_name
            model.red_mode = settings.red_mode
            model.updated_at = datetime.utcnow()
            session.commit()
            session.refresh(model)
            entity = model.to_entity()
        else:
            # Should not happen if get_settings is called first/init logic holds, but safe fallback
            model = SettingsModel(
                id=1,
                printer_identifier=settings.printer_identifier,
                printer_model=settings.printer_model,
                label_name=settings.label_name,
                red_mode=settings.red_mode,
                updated_at=datetime.utcnow()
            )
            session.add(model)
            session.commit()
            session.refresh(model)
            entity = model.to_entity()
            
        session.close()
        return entity
