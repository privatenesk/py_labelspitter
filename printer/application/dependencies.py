from printer.infrastructure.adapters.printer_file import FilePrinterAdapter
from printer.infrastructure.adapters.printer_brother import BrotherPrinterAdapter
from printer.infrastructure.adapters.sqlite_repo import SqliteJobRepository
from printer.infrastructure.adapters.settings_repo import SqliteSettingsRepository
from printer.application.usecase.print_label import PrintLabelUseCase
from printer.application.usecase.get_jobs import GetPrintJobsUseCase
import os

def create_print_label_use_case() -> PrintLabelUseCase:
    db_repo = SqliteJobRepository()
    settings_repo = SqliteSettingsRepository(db_repo)
    
    settings = settings_repo.get_settings()
    
    backend = os.environ.get('BROTHER_PRINTER_BACKEND', 'file')
    print(f"Using backend: {backend}")
    
    if backend == 'usb':
        # Dynamic Detection Logic - Check if we should detect and update settings
        if os.environ.get('BROTHER_LABEL_DETECT', 'False').lower() == 'true':
            try:
                from printer.infrastructure.adapters.brother_utils import detect_label
                print("Attempting to detect label type from printer...")
                detected = detect_label()
                if detected:
                    print(f"Dynamic Detection Result: {detected}")
                    if detected['label_name'] != settings.label_name or detected['red'] != settings.red_mode:
                        print("Detected mismatch. Updating settings in DB.")
                        settings.label_name = detected['label_name']
                        settings.red_mode = detected['red']
                        settings = settings_repo.save_settings(settings)
                    print(f"Refined Config -> Label: {settings.label_name}, Red: {settings.red_mode}")
                else:
                    print("Label detection returned None. Using stored settings.")
            except ImportError:
                print("Could not import brother_utils (pyusb missing?). Using stored settings.")
            except Exception as e:
                print(f"Error during label detection: {e}. Using stored settings.")

        print(f"FINAL CONFIG: ID={settings.printer_identifier}, Model={settings.printer_model}, Label={settings.label_name}, RED={settings.red_mode}")
        printer_adapter = BrotherPrinterAdapter(
            printer_identifier=settings.printer_identifier,
            model=settings.printer_model,
            label_name=settings.label_name,
            red=settings.red_mode
        )
    else:
        printer_adapter = FilePrinterAdapter()
        
    return PrintLabelUseCase(printer_port=printer_adapter, job_repo=db_repo)

def create_get_print_jobs_use_case() -> GetPrintJobsUseCase:
    db_repo = SqliteJobRepository()
    return GetPrintJobsUseCase(job_repo=db_repo)

def create_settings_repository() -> SqliteSettingsRepository:
    db_repo = SqliteJobRepository()
    return SqliteSettingsRepository(db_repo)
