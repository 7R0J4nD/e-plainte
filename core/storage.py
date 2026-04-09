import os
import uuid
from fastapi import UploadFile

UPLOAD_DIR = "uploads/complaints"

if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)


def save_upload_file(upload_file: UploadFile) -> str:
    # Générer un nom unique pour éviter les collisions
    extension = os.path.splitext(upload_file.filename)[1]
    unique_filename = f"{uuid.uuid4()}{extension}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)

    with open(file_path, "wb") as buffer:
        buffer.write(upload_file.file.read())

    return file_path

