import asyncio
import os
import json
from unstructured_client import UnstructuredClient
from unstructured_client.models import shared, errors
from dotenv import load_dotenv

# Load API key from .env
load_dotenv()
api_key = os.getenv("UNSTRUCTURED_API_KEY")

# Initialize the client
client = UnstructuredClient(api_key_auth=api_key)

# Partition a single file asynchronously
async def partition_file_via_api(filename):
    req = {
        "partition_parameters": {
            "files": {
                "content": open(filename, "rb"),
                "file_name": os.path.basename(filename),
            },
            "strategy": shared.Strategy.AUTO,
            "vlm_model": "gpt-4o",
            "vlm_model_provider": "openai",
            "languages": ["eng"],
            "split_pdf_page": True, 
            "split_pdf_allow_failed": True,
            "split_pdf_concurrency_level": 15
        }
    }

    try:
        res = await client.general.partition_async(request=req)
        return res.elements
    except errors.UnstructuredClientError as e:
        print(f"Error partitioning {filename}: {e.message}")
        return []

# Process one file and save result as JSON
# Process one file and save result as JSON
async def process_file_and_save_result(input_filename, output_dir):
    elements = await partition_file_via_api(input_filename)

    if elements:
        results_name = f"{os.path.basename(input_filename)}.json"
        output_filename = os.path.join(output_dir, results_name)

        # elements are already dicts, so no .dict() needed
        with open(output_filename, "w", encoding="utf-8") as f:
            json.dump(elements, f, indent=2)
        print(f"Saved OCR output for {input_filename} → {output_filename}")

# Get all image files in a directory
def load_image_filenames_in_directory(input_dir):
    filenames = []
    for root, _, files in os.walk(input_dir):
        for file in files:
                filenames.append(os.path.join(root, file))
    return filenames

# Main async function to process all images
async def process_images():
    input_dir = "test_data_converted"
    output_dir = "results/unstructured"
    os.makedirs(output_dir, exist_ok=True)

    filenames = load_image_filenames_in_directory(input_dir)
    print(f"Found {len(filenames)} image files to process.")

    tasks = [process_file_and_save_result(f, output_dir) for f in filenames]
    await asyncio.gather(*tasks)

if __name__ == "__main__":
    asyncio.run(process_images())
