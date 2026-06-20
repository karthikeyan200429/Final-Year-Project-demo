"""Debug script to replicate the /ocr route and print full errors."""
import sys, os, traceback
sys.path.append(os.path.abspath('e:/Final year project/backend'))

from ocr.preprocess import preprocess_image
from ocr.extractor import extract_text, generate_pdf, tessdata_config
from ocr.nlp_engine import NLPEngine
import pytesseract

print(f"Tesseract cmd: {pytesseract.pytesseract.tesseract_cmd}")
print(f"Tessdata config: '{tessdata_config}'")

# Check tesseract version
try:
    ver = pytesseract.get_tesseract_version()
    print(f"Tesseract version: {ver}")
except Exception as e:
    print(f"Tesseract version check failed: {e}")

file_path = "e:/Final year project/test_input.png"

try:
    print("\n--- Step 1: Preprocess ---")
    processed_img = preprocess_image(file_path)
    print(f"Processed image size: {processed_img.size}, mode: {processed_img.mode}")
    
    print("\n--- Step 2: Extract text (lang=eng) ---")
    text = extract_text(processed_img, lang='eng')
    print(f"Extracted text length: {len(text)}")
    print(f"Text: {repr(text)}")
    
    print("\n--- Step 3: NLP Engine ---")
    cleaned_text, entities = NLPEngine.process(text)
    print(f"Cleaned text: {repr(cleaned_text)}")
    print(f"Entities: {entities}")
    
    print("\n--- Step 4: Generate PDF ---")
    pdf_path = "e:/Final year project/debug_output.pdf"
    generate_pdf(cleaned_text, file_path, pdf_path)
    print(f"PDF generated at: {pdf_path}")
    
    print("\n=== ALL STEPS PASSED ===")
    
except Exception as e:
    print(f"\n!!! ERROR at step above !!!")
    print(f"Error type: {type(e).__name__}")
    print(f"Error message: {e}")
    traceback.print_exc()
