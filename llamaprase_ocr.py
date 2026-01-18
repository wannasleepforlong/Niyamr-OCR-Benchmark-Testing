import os
from llama_cloud_services import LlamaParse
from dotenv import load_dotenv
load_dotenv()

LLAMA_CLOUD_API_KEY = os.getenv("LLAMA_CLOUD_API_KEY")
# ---------------- CONFIG ----------------
INPUT_DIR = "test_data"
OUTPUT_DIR = "results/llamaparse"

MD_DIR = os.path.join(OUTPUT_DIR, "markdown")
TXT_DIR = os.path.join(OUTPUT_DIR, "text")
IMG_DIR = os.path.join(OUTPUT_DIR, "images")
RAW_DIR = os.path.join(OUTPUT_DIR, "raw")

for d in [MD_DIR, TXT_DIR, IMG_DIR, RAW_DIR]:
    os.makedirs(d, exist_ok=True)

# ---------------~------------------------

parser = LlamaParse(
    api_key=LLAMA_CLOUD_API_KEY,
    tier="agentic",
    version="latest",
    output_tables_as_HTML=True,
    precise_bounding_box=True,
)


files = [
    os.path.join(INPUT_DIR, f)
    for f in os.listdir(INPUT_DIR)
]

# Parse (batch)
results = parser.parse(files)

for result in results:
    base_name = os.path.splitext(os.path.basename(result.file_name))[0]

    # ---- Markdown (page-wise) ----
    md_docs = result.get_markdown_documents(split_by_page=True)
    for i, doc in enumerate(md_docs):
        with open(f"{MD_DIR}/{base_name}_page_{i+1}.md", "w", encoding="utf-8") as f:
            f.write(doc.text)

    # ---- Text (single file) ----
    txt_docs = result.get_text_documents(split_by_page=False)
    with open(f"{TXT_DIR}/{base_name}.txt", "w", encoding="utf-8") as f:
        for doc in txt_docs:
            f.write(doc.text + "\n")

    # ---- Images ----
    result.get_image_documents(
        include_screenshot_images=True,
        include_object_images=False,
        image_download_dir=os.path.join(IMG_DIR, base_name),
    )

    # ---- Raw page-wise dump (debug / inspection) ----
    for i, page in enumerate(result.pages):
        with open(f"{RAW_DIR}/{base_name}_page_{i+1}.txt", "w", encoding="utf-8") as f:
            f.write("TEXT:\n")
            f.write(page.text or "")
            f.write("\n\nMARKDOWN:\n")
            f.write(page.md or "")
            f.write("\n\nSTRUCTURED DATA:\n")
            f.write(str(page.structuredData))

print("✅ Parsing & saving completed.")
