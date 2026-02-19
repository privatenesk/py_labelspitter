from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import List
from ...application import PrintLabelUseCase, GetPrintJobsUseCase
from ...application.dependencies import create_print_label_use_case, create_get_print_jobs_use_case

router = APIRouter()
templates = Jinja2Templates(directory="templates")

class PrintRequest(BaseModel):
    lines: List[str]

@router.put("/api/print/")
async def print_label(request: PrintRequest, use_case: PrintLabelUseCase = Depends(create_print_label_use_case)):
    job = use_case.execute(request.lines)
    if job.status == "ERROR":
        raise HTTPException(status_code=500, detail=job.output_path)
    return job

@router.get("/")
async def index(request: Request, page: int = 1, limit: int = 50, use_case: GetPrintJobsUseCase = Depends(create_get_print_jobs_use_case)):
    offset = (page - 1) * limit
    jobs = use_case.execute(limit=limit, offset=offset)
    return templates.TemplateResponse(request=request, name="index.html", context={"jobs": jobs, "page": page, "limit": limit})

# Settings Endpoints
from ...infrastructure.adapters.settings_repo import SqliteSettingsRepository
from ...application.dependencies import create_settings_repository
from ...domain.entities import PrinterSettings

class SettingsSchema(BaseModel):
    printer_identifier: str
    printer_model: str
    label_name: str
    red_mode: bool

@router.get("/api/settings")
async def get_settings(repo: SqliteSettingsRepository = Depends(create_settings_repository)):
    settings = repo.get_settings()
    return settings

@router.put("/api/settings")
async def update_settings(settings_in: SettingsSchema, repo: SqliteSettingsRepository = Depends(create_settings_repository)):
    current_settings = repo.get_settings()
    current_settings.printer_identifier = settings_in.printer_identifier
    current_settings.printer_model = settings_in.printer_model
    current_settings.label_name = settings_in.label_name
    current_settings.red_mode = settings_in.red_mode
    
    updated = repo.save_settings(current_settings)
    return updated
