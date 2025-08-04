import os
from pathlib import Path
from fastapi import UploadFile, HTTPException, status

# Create uploads directory if it doesn't exist
def ensure_upload_directory(directory: str):
    os.makedirs(directory, exist_ok=True)

# Save uploaded file
async def save_upload_file(upload_file: UploadFile, directory: str) -> str:
    ensure_upload_directory(directory)
    
    # Create a unique filename
    file_path = os.path.join(directory, upload_file.filename)
    
    # Write file contents
    with open(file_path, "wb") as buffer:
        content = await upload_file.read()
        buffer.write(content)
    
    return file_path

# Simple text extraction from document files (placeholder)
def extract_text_from_document(file_path: str, file_type: str) -> str:
    try:
        # For demo purposes, we'll just read the file as text
        # In a real implementation, you would use proper extraction libraries
        with open(file_path, 'rb') as file:
            # Extract text content from the file
            content = file.read()
            # Extract text that appears to be ASCII
            text = ''.join(chr(b) for b in content if 32 <= b < 127)
            return text
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Failed to extract text from {file_type}: {str(e)}"
        )

# Extract text from resume file based on extension
def extract_text_from_resume(file_path: str) -> str:
    file_extension = Path(file_path).suffix.lower()
    
    if file_extension == ".pdf":
        return extract_text_from_document(file_path, "PDF")
    elif file_extension == ".docx":
        return extract_text_from_document(file_path, "DOCX")
    else:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Unsupported file format. Only PDF and DOCX files are supported."
        )

# Validate file extension
def validate_file_extension(filename: str) -> bool:
    allowed_extensions = [".pdf", ".docx"]
    file_extension = Path(filename).suffix.lower()
    
    return file_extension in allowed_extensions
