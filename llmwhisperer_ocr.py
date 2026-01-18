import sys
from dotenv import load_dotenv
import os
import unstract.llmwhisperer_client


def error_exit(error_message):
    print(error_message)
    sys.exit(1)

def ocr_image(file_path, api_key, pages_list=None):
    """
    Perform OCR on an image using LLMWhispererClient.
    Args:
        file_path (str): Path to the image file (PNG, JPG, etc.)
        api_key (str): API key for LLMWhispererClient
        pages_list (list, optional): Not used for images, only for PDFs.
    Returns:
        str: Extracted text from the image.
    """
    llmw = LLMWhispererClient(api_key=api_key)
    try:
        result = llmw.whisper(file_path=file_path, pages_to_extract=pages_list)
        extracted_text = result.get("extracted_text", "")
        return extracted_text
    except LLMWhispererClientException as e:
        error_exit(f"OCR failed: {e}")

def main():
    # Load .env variables
    load_dotenv()

    api_key = os.getenv("LLMWHISPERER_API_KEY")  # <-- set this in your .env file
    if not api_key:
        error_exit("LLMWHISPERER_API_KEY not found in .env")
    
    image_path = "assets/docs/ScannedImage.png"  # <-- replace with your PNG path
    extracted_text = ocr_image(image_path, api_key)
    
    print("===== OCR Extracted Text =====")
    print(extracted_text)
    
    # Optional: Save as Markdown file
    md_path = "results/ScannedImage.md"
    os.makedirs("results", exist_ok=True)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(extracted_text)
    print(f"\nSaved OCR output as Markdown: {md_path}")

if __name__ == "__main__":
    main()
