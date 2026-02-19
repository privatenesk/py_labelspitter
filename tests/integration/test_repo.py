import pytest
import os
import shutil
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from printer.infrastructure.adapters.sqlite_repo import SqliteJobRepository, Base
from printer.domain.entities import LabelJob

# Use a file-based DB for testing to ensure persistence logic works, 
# but clean it up afterwards. Or use :memory:
TEST_DB_URL = "sqlite:///./test_label_station.db"

@pytest.fixture
def repo():
    # Setup
    if os.path.exists("./test_label_station.db"):
        os.remove("./test_label_station.db")
        
    repository = SqliteJobRepository(db_path=TEST_DB_URL)
    yield repository
    
    # Teardown
    if os.path.exists("./test_label_station.db"):
        os.remove("./test_label_station.db")

def test_repo_save_and_get(repo):
    job = LabelJob(id="test_id_123", text_lines=["Test Line"], status="PENDING")
    saved_job = repo.save(job)
    
    assert saved_job.id == "test_id_123"
    assert saved_job.status == "PENDING"
    
    jobs = repo.get_all()
    assert len(jobs) == 1
    assert jobs[0].id == saved_job.id
    assert jobs[0].text_lines == ["Test Line"]
