"""
EP-133 Keycap Generator API
===========================
FastAPI server for generating keycap STLs.
"""

import os
import io
import zipfile
from typing import Optional
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Import our generator (will work once dependencies are installed)
# from keycap_generator import create_engraved_keycap, load_stl
# from font_to_mesh import text_to_mesh

app = FastAPI(
    title="EP-133 Keycap Generator",
    description="Generate 3D printable keycaps with custom engravings",
    version="1.0.0"
)

# Allow CORS for your Vercel app
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "https://bb-ep-tool-plus.vercel.app",
        "https://*.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Config
UPLOAD_DIR = "uploads"
OUTPUT_DIR = "output"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)


class KeycapConfig(BaseModel):
    """Configuration for a single keycap."""
    name: str
    character: str
    text_size: float = 10.0
    engrave_depth: float = 0.8


class GenerateRequest(BaseModel):
    """Request to generate keycaps."""
    keycaps: list[KeycapConfig]
    font_name: Optional[str] = "digitalix.ttf"


@app.get("/")
async def root():
    """Health check."""
    return {
        "status": "ok",
        "service": "EP-133 Keycap Generator",
        "version": "1.0.0"
    }


@app.get("/fonts")
async def list_fonts():
    """List available fonts."""
    fonts = []
    if os.path.exists(UPLOAD_DIR):
        for f in os.listdir(UPLOAD_DIR):
            if f.endswith(('.ttf', '.otf')):
                fonts.append(f)
    return {"fonts": fonts}


@app.post("/upload/font")
async def upload_font(file: UploadFile = File(...)):
    """Upload a TTF/OTF font file."""
    if not file.filename.endswith(('.ttf', '.otf')):
        raise HTTPException(400, "Only .ttf and .otf files allowed")

    filepath = os.path.join(UPLOAD_DIR, file.filename)
    with open(filepath, "wb") as f:
        content = await file.read()
        f.write(content)

    return {"status": "uploaded", "filename": file.filename}


@app.post("/generate")
async def generate_keycaps(request: GenerateRequest):
    """
    Generate keycap STLs and return as ZIP.

    Example request:
    {
        "keycaps": [
            {"name": "0", "character": "0"},
            {"name": "1", "character": "1"},
            ...
        ],
        "font_name": "digitalix.ttf"
    }
    """
    # This is a placeholder - actual implementation requires the dependencies
    # In production, this would:
    # 1. Load the base keycap STL
    # 2. Load the font
    # 3. Generate each keycap with engraving
    # 4. Package as ZIP and return

    return {
        "status": "pending",
        "message": "Generator not yet fully implemented - install dependencies first",
        "keycaps_requested": len(request.keycaps)
    }


@app.get("/generate/{character}")
async def generate_single(character: str, font: str = "digitalix.ttf",
                          size: float = 10.0, depth: float = 0.8):
    """
    Generate a single keycap STL.

    Example: GET /generate/5?font=digitalix.ttf&size=10&depth=0.8
    """
    # Placeholder
    return {
        "status": "pending",
        "character": character,
        "font": font,
        "size": size,
        "depth": depth
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
