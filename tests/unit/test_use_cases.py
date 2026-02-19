import pytest
from unittest.mock import Mock, MagicMock
from printer.application.usecase.print_label import PrintLabelUseCase
from printer.application.usecase.get_jobs import GetPrintJobsUseCase
from printer.domain.ports import PrinterPort, JobRepositoryPort
from printer.domain.entities import LabelJob

class MockPrinter(PrinterPort):
    def print(self, lines, job_id=None):
        return "mock_output_path"

class MockRepo(JobRepositoryPort):
    def save(self, job):
        return job
    def get_all(self):
        return []

def test_print_label_use_case_success():
    printer = MockPrinter()
    repo = MockRepo()
    use_case = PrintLabelUseCase(printer, repo)
    
    lines = ["Hello", "Unit Test"]
    job = use_case.execute(lines)
    
    assert job.status == "SUCCESS"
    assert job.output_path == "mock_output_path"
    assert job.text_lines == lines
    assert isinstance(job.id, str)
    assert len(job.id) > 10 # Check it's a timestamp-ish string

def test_print_label_use_case_failure():
    printer = MockPrinter()
    printer.print = Mock(side_effect=Exception("Printer Error"))
    repo = MockRepo()
    use_case = PrintLabelUseCase(printer, repo)
    
    lines = ["Hello", "Error"]
    job = use_case.execute(lines)
    
    assert job.status == "ERROR"
    assert "Printer Error" in job.output_path
