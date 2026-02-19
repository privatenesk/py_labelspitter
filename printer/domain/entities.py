from dataclasses import dataclass
from datetime import datetime
from typing import List

@dataclass
class LabelJob:
    id: str = None
    text_lines: List[str] = None
    status: str = "PENDING"
    output_path: str = None
    created_at: datetime = None

@dataclass
class PrinterSettings:
    id: int = 1  # Singleton settings row
    printer_identifier: str = "usb://0x04f9:0x209b"
    printer_model: str = "QL-800"
    label_name: str = "62"
    red_mode: bool = True
    updated_at: datetime = None
