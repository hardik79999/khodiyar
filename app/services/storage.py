import os
import uuid
import aiofiles
from fastapi import UploadFile, HTTPException

# Images save karne ke liye base directory
UPLOAD_DIR = "uploads/products"
os.makedirs(UPLOAD_DIR, exist_ok=True)

async def save_product_image(upload_file: UploadFile) -> str:
    """Async function to save uploaded image securely"""
    
    # 1. Security Check: Sirf images allow karein
    allowed_content_types = ["image/jpeg", "image/png", "image/webp"]
    if upload_file.content_type not in allowed_content_types:
        raise HTTPException(status_code=400, detail="Invalid file type. Only JPG, PNG, and WEBP allowed.")
    
    # 2. Secure Filename: Original naam replace karein taaki hacking (path traversal) na ho
    ext = upload_file.filename.split(".")[-1]
    secure_file_name = f"{uuid.uuid4()}.{ext}"
    file_path = os.path.join(UPLOAD_DIR, secure_file_name)

    # 3. Async Write (File ko chunks me server par save karna)
    async with aiofiles.open(file_path, 'wb') as out_file:
        # Pura content read karke write kar rahe hain
        content = await upload_file.read() 
        await out_file.write(content)
    
    # 4. Database me save karne ke liye relative URL return karein
    # Isko FastAPI me as a static file serve karna hoga
    return f"/static/products/{secure_file_name}"