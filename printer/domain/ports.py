from abc import ABC, abstractmethod
from typing import List, Optional
from .entities import LabelJob

class PrinterPort(ABC):
    @abstractmethod
    def print(self, lines: List[str], job_id: str = None) -> str:
        """
        Prints the label and returns an identifier (e.g. file path or success message).
        Raises Exception on failure.
        """
        pass

class JobRepositoryPort(ABC):
    @abstractmethod
    def save(self, job: LabelJob) -> LabelJob:
        """
        Saves the job and returns the updated entity (e.g. with ID).
        """
        pass

    @abstractmethod
    def get_all(self, limit: int = 50, offset: int = 0) -> List[LabelJob]:
        """
        Returns jobs with pagination.
        """
        pass

class SettingsRepositoryPort(ABC):
    @abstractmethod
    def get_settings(self) -> 'PrinterSettings':
        """
        Returns the current printer settings.
        """
        pass

    @abstractmethod
    def save_settings(self, settings: 'PrinterSettings') -> 'PrinterSettings':
        """
        Saves and returns the updated printer settings.
        """
        pass
