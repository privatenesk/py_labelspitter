from typing import List
from printer.domain.entities import LabelJob
from printer.domain.ports import JobRepositoryPort

class GetPrintJobsUseCase:
    def __init__(self, job_repo: JobRepositoryPort):
        self.job_repo = job_repo

    def execute(self, limit: int = 50, offset: int = 0) -> List[LabelJob]:
        return self.job_repo.get_all(limit=limit, offset=offset)
