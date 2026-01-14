from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import os

from app.rife_engine import run_rife

app = FastAPI()

# Serve static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Serve index.html at /
@app.get("/")
def home():
    return FileResponse("static/index.html")


@app.post("/slowmo")
async def slowmo(
    file: UploadFile = File(...),
    slow_factor: int = Form(...)
):
    uploads_dir = "uploads"
    os.makedirs(uploads_dir, exist_ok=True)

    input_path = os.path.join(uploads_dir, file.filename)

    # Save uploaded file
    with open(input_path, "wb") as f:
        f.write(await file.read())

    # Run RIFE slow motion
    out_path = run_rife(input_path, slow_factor)

    # Return download link
    filename = os.path.basename(out_path)
    return {
        "message": "Slow motion video ready!",
        "download_url": f"/download/{filename}"
    }


@app.get("/download/{filename}")
def download(filename: str):
    path = os.path.join("outputs", filename)
    return FileResponse(path)

