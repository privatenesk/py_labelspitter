from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from printer.infrastructure.web.endpoints import router
import uvicorn
import os

app = FastAPI(title="Label Station")

# Mount Static Files (for CSS/JS if needing custom ones, and for Media/Debug images)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Ensure media directory exists
os.makedirs("media", exist_ok=True)
app.mount("/media", StaticFiles(directory="media"), name="media")

app.include_router(router)

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
