import pytest
import os
import shutil
from printer.infrastructure.adapters.printer_file import FilePrinterAdapter

TEST_MEDIA_DIR = "tests/test_media"

@pytest.fixture
def adapter():
    if os.path.exists(TEST_MEDIA_DIR):
        shutil.rmtree(TEST_MEDIA_DIR)
    
    adapter = FilePrinterAdapter(output_dir=TEST_MEDIA_DIR)
    yield adapter
    
    if os.path.exists(TEST_MEDIA_DIR):
        shutil.rmtree(TEST_MEDIA_DIR)

def test_file_printer_generates_image(adapter):
    lines = ["Test", "Image"]
    job_id = "test_123"
    output_path = adapter.print(lines, job_id=job_id)
    
    assert os.path.exists(output_path)
    assert output_path.startswith(TEST_MEDIA_DIR)
    assert output_path.endswith("label_test_123.png")
