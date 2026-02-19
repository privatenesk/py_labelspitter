import pytest
from printer.domain.entities import LabelJob

def test_label_job_creation():
    job = LabelJob(text_lines=["Line 1", "Line 2"])
    assert job.text_lines == ["Line 1", "Line 2"]
    assert job.status == "PENDING"
    assert job.output_path is None
