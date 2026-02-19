import pytest
from fastapi.testclient import TestClient
from main import app
from printer.infrastructure.adapters.printer_file import FilePrinterAdapter
from printer.infrastructure.adapters.sqlite_repo import SqliteJobRepository
from printer.domain.entities import LabelJob
import os
import shutil
from unittest.mock import MagicMock
from datetime import datetime
from printer.application.dependencies import create_print_label_use_case, create_get_print_jobs_use_case
from printer.application.usecase.print_label import PrintLabelUseCase
from printer.application.usecase.get_jobs import GetPrintJobsUseCase

@pytest.fixture(scope="module")
def test_client():
    # Setup env vars BEFORE client usage if possible, though mostly affects runtime
    # os.environ['BROTHER_PRINTER_BACKEND'] = 'file' # No longer needed with mocking
    # os.environ['LABEL_STATION_DB_PATH'] = "sqlite:///test_e2e_label_station.db" # No longer needed with mocking
    
    # Clean up previous runs - No longer needed with mocking
    # if os.path.exists("test_e2e_label_station.db"):
    #     os.remove("test_e2e_label_station.db")

    # Mock PrintLabelUseCase
    mock_use_case = MagicMock(spec=PrintLabelUseCase)
    mock_use_case.execute.return_value = LabelJob(
        id="test_id_123",
        text_lines=["E2E", "Test"],
        status="SUCCESS",
        output_path="media/label_2023_test.png",
        created_at=datetime.now()
    )
    
    # Mock GetPrintJobsUseCase
    mock_history_use_case = MagicMock(spec=GetPrintJobsUseCase)
    mock_history_use_case.execute.return_value = [
        LabelJob(id="hist_1", text_lines=["Hist"], status="SUCCESS", output_path="media/label_hist.png", created_at=datetime.now())
    ]

    app.dependency_overrides[create_print_label_use_case] = lambda: mock_use_case
    app.dependency_overrides[create_get_print_jobs_use_case] = lambda: mock_history_use_case

    with TestClient(app) as client:
        yield client
    
    # Teardown
    app.dependency_overrides = {}
    # if os.path.exists("test_e2e_label_station.db"): # No longer needed with mocking
    #     os.remove("test_e2e_label_station.db")

def test_print_endpoint(test_client):
    response = test_client.put("/api/print/", json={"lines": ["E2E", "Test"]})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "SUCCESS"
    assert data["text_lines"] == ["E2E", "Test"]
    # ID is timestamp based now, so filename should contain it
    assert "media/label_20" in data["output_path"]

def test_index_endpoint(test_client):
    response = test_client.get("/")
    assert response.status_code == 200
    assert "Label Station" in response.text
    # usage of output path/link in template
    assert "View PNG" in response.text
    assert "media/label_" in response.text
