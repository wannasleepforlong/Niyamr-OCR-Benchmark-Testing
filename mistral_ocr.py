import os
import base64
from mistralai import Mistral
from dotenv import load_dotenv
from pathlib import Path

# Load API key
load_dotenv()
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")

# Initialize client
client = Mistral(api_key=MISTRAL_API_KEY)

# Input & output directories
INPUT_DIR = Path("test_data")
BASE_DIR = Path("results/mistral_ocr")
IMG_DIR = BASE_DIR / "images"
MD_DIR = BASE_DIR / "markdown"
TXT_DIR = BASE_DIR / "text"
TABLE_DIR = BASE_DIR / "tables"

for d in [BASE_DIR, IMG_DIR, MD_DIR, TXT_DIR, TABLE_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# Supported image extensions
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".PNG", ".JPG", ".JPEG", ".WEBP"}

# Get all images
image_files = [f for f in INPUT_DIR.iterdir() if f.suffix in IMAGE_EXTS]
image_files.sort()  # optional: sort alphabetically

for idx, image_path in enumerate(image_files, start=1):
    print(f"Processing {image_path.name} ...")

    # Upload image
    with open(image_path, "rb") as f:
        uploaded_image = client.files.upload(
            file={"file_name": image_path.name, "content": f},
            purpose="ocr"
        )

    signed_url = client.files.get_signed_url(file_id=uploaded_image.id)

    # OCR processing
    ocr_response = client.ocr.process(
        model="mistral-ocr-latest",
        document={"type": "image_url", "image_url": signed_url.url},
        table_format="markdown",      # Extract tables as Markdown
        include_image_base64=True
    )

    # Save each page
    for page in ocr_response.pages:
        # Markdown
        md_file = MD_DIR / f"{image_path.stem}_page_{page.index}.md"
        with open(md_file, "w", encoding="utf-8") as f:
            f.write(page.markdown or "")

        # Plain text
        txt_file = TXT_DIR / f"{image_path.stem}_page_{page.index}.txt"
        with open(txt_file, "w", encoding="utf-8") as f:
            f.write(page.markdown.replace("\n\n", "\n") if page.markdown else "")

        # Save tables separately
        for t_idx, table in enumerate(page.tables):
            table_file = TABLE_DIR / f"{image_path.stem}_page_{page.index}_table_{t_idx}.md"
            with open(table_file, "w", encoding="utf-8") as f:
                # Mistral returns table either as markdown or html depending on table_format
                f.write(table.content or "")

        # Images from OCR   
        for i, img in enumerate(page.images):
            if img.image_base64:
                img_data = base64.b64decode(img.image_base64)
                img_file = IMG_DIR / f"{image_path.stem}_page_{page.index}_img_{i}.png"
                with open(img_file, "wb") as f:
                    f.write(img_data)

print("All images, tables, and OCR content saved successfully!")
