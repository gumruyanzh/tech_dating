import os
import uuid
from typing import Optional
from fastapi import UploadFile, HTTPException
from PIL import Image
from app.core.config import settings


ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "gif"}
MAX_IMAGE_SIZE = (1920, 1920)  # Max width and height


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


async def save_profile_photo(file: UploadFile, user_id: int) -> str:
    """
    Save and process profile photo
    Returns the relative path to the saved file
    """
    if not allowed_file(file.filename):
        raise HTTPException(status_code=400, detail="Invalid file type. Allowed: jpg, jpeg, png, gif")

    # Check file size
    contents = await file.read()
    if len(contents) > settings.MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail=f"File too large. Max size: {settings.MAX_FILE_SIZE} bytes")

    # Reset file pointer
    await file.seek(0)

    # Generate unique filename
    file_extension = file.filename.rsplit(".", 1)[1].lower()
    unique_filename = f"{user_id}_{uuid.uuid4().hex}.{file_extension}"
    file_path = os.path.join(settings.UPLOAD_DIR, unique_filename)

    # Ensure upload directory exists
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

    # Save and optimize image
    try:
        image = Image.open(file.file)

        # Convert RGBA to RGB if necessary
        if image.mode in ("RGBA", "LA", "P"):
            background = Image.new("RGB", image.size, (255, 255, 255))
            if image.mode == "P":
                image = image.convert("RGBA")
            background.paste(image, mask=image.split()[-1] if image.mode == "RGBA" else None)
            image = background

        # Resize if too large
        image.thumbnail(MAX_IMAGE_SIZE, Image.Resampling.LANCZOS)

        # Save with optimization
        image.save(file_path, optimize=True, quality=85)

        return file_path
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error processing image: {str(e)}")


def delete_profile_photo(file_path: Optional[str]) -> None:
    """Delete profile photo from filesystem"""
    if file_path and os.path.exists(file_path):
        try:
            os.remove(file_path)
        except Exception as e:
            print(f"Error deleting file {file_path}: {str(e)}")
