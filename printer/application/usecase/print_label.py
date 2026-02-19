from typing import List
from datetime import datetime
from printer.domain.entities import LabelJob
from printer.domain.ports import PrinterPort, JobRepositoryPort

class PrintLabelUseCase:
    def __init__(self, printer_port: PrinterPort, job_repo: JobRepositoryPort):
        self.printer_port = printer_port
        self.job_repo = job_repo

    def execute(self, lines: List[str]) -> LabelJob:
        # Generate ID: YYYYMMDD-HHMMSS-microseconds
        now = datetime.now()
        timestamp_id = now.strftime("%Y%m%d-%H%M%S-%f")

        output_path = "UNKNOWN"
        status = "PENDING"
        
        try:
            output_path = self.printer_port.print(lines, job_id=timestamp_id)
            status = "SUCCESS"
        except Exception as e:
            status = "ERROR"
            output_path = str(e)

        job = LabelJob(
            id=timestamp_id,
            text_lines=lines,
            status=status,
            output_path=output_path,
            created_at=now
        )
        
        saved_job = self.job_repo.save(job)
        return saved_job
